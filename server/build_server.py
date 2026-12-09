#!/usr/bin/env python3
"""Parallel isolated scratch build of the 6 TH2018 server binaries.

รันจาก root ของซอร์สเซิร์ฟเวอร์ (สาขา november-2018 + แพตช์ 0001..0014):

    python3 build_server.py --source . --output out

ผลลัพธ์: out/bin/{LoginServer,Messenger,Connector,Helper,SubHelper,GameServer}
         out/logs/*.log  และ out/build_manifest.json
"""
import argparse, concurrent.futures, hashlib, json, os, shlex, subprocess, time
from pathlib import Path

COMPONENTS = ['LoginServer', 'Messenger', 'Connector', 'Helper', 'SubHelper', 'GameServer']


def digest(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--source', type=Path, default=Path.cwd())
    ap.add_argument('--output', type=Path, default=Path.cwd() / 'out')
    ap.add_argument('--jobs', type=int, default=max(2, min(8, (os.cpu_count() or 4))))
    a = ap.parse_args()

    src = a.source.resolve()
    out = a.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    logdir = out / 'logs'
    logdir.mkdir(exist_ok=True)

    pkgs = ['botan-2', 'liblog4cxx', 'jsoncpp', 'mariadb', 'libcurl', 'openssl']
    cflags = shlex.split(subprocess.check_output(['pkg-config', '--cflags', *pkgs], text=True))
    libs = shlex.split(subprocess.check_output(['pkg-config', '--libs', *pkgs], text=True))
    flags = [
        '-std=gnu++11', '-O1', '-g0', '-pthread', '-D_THREAD_SAFE',
        '-DLC_TLD=4', '-DBOOST_BIND_GLOBAL_PLACEHOLDERS',
        '-I' + str(src / 'ShareLib'), *cflags,
    ]
    epoch = int(os.environ.get('SOURCE_DATE_EPOCH', '1733000000'))
    (src / 'ShareLib/svn_info.h').write_text(
        f'static const char* last_svn_revision="Fam Hawaii TH2018 GitHub build";\n'
        f'static const int compile_time = {epoch} ^ 0x12345678;\n',
        encoding='utf-8',
    )

    h = hashlib.sha256(json.dumps(flags).encode())
    for p in sorted(src.rglob('*.h')):
        h.update(str(p.relative_to(src)).encode())
        h.update(p.read_bytes())
    headerhash = h.hexdigest()

    tasks = []
    for p in sorted((src / 'ShareLib').glob('*.cpp')):
        if p.name == 'LCHttps.cpp':      # ใช้ OpenSSL 0.9.8 API -> ข้าม (ไม่มีใครเรียกใช้)
            continue
        tasks.append(('ShareLib', p))
    for comp in COMPONENTS:
        for p in sorted((src / comp).glob('*.cpp')):
            tasks.append((comp, p))

    def compile_one(item):
        comp, p = item
        rel = p.relative_to(src)
        dest = out / 'obj' / rel.with_suffix('.o')
        dest.parent.mkdir(parents=True, exist_ok=True)
        stamp = dest.with_suffix('.sha256')
        sig = hashlib.sha256((headerhash + digest(p) + comp).encode()).hexdigest()
        if dest.exists() and stamp.exists() and stamp.read_text() == sig:
            return comp, str(rel), 0, dest, True
        cmd = ['g++', *flags]
        if comp == 'GameServer':
            cmd.append('-D__GAME_SERVER__')
        cmd += ['-c', str(p), '-o', str(dest)]
        r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='replace')
        (logdir / (str(rel).replace('/', '_') + '.log')).write_text(r.stdout, encoding='utf-8')
        if r.returncode == 0:
            stamp.write_text(sig)
        elif dest.exists():
            dest.unlink()
        return comp, str(rel), r.returncode, dest, False

    t0 = time.time()
    print(f'Compiling {len(tasks)} translation units with {a.jobs} workers...', flush=True)
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=a.jobs) as ex:
        futs = [ex.submit(compile_one, t) for t in tasks]
        for idx, f in enumerate(concurrent.futures.as_completed(futs), 1):
            comp, rel, code, dest, cached = f.result()
            results.append((comp, rel, code, dest, cached))
            if code != 0 or idx % 25 == 0 or idx == len(tasks):
                status = 'PASS' if code == 0 else 'FAIL'
                print(f'[{idx}/{len(tasks)}] {status} {rel}', flush=True)

    failed = [r for r in results if r[2] != 0]
    if failed:
        for comp, rel, code, _, _ in failed:
            print('FAILED:', rel)
        raise SystemExit(1)

    shared_objs = [str(r[3]) for r in sorted(results, key=lambda x: x[1]) if r[0] == 'ShareLib']
    archive = out / 'libSharelib.a'
    if archive.exists():
        archive.unlink()
    subprocess.run(['ar', 'rcs', str(archive), *shared_objs], check=True)

    bindir = out / 'bin'
    bindir.mkdir(exist_ok=True)
    manifest = {'elapsed_sec': None, 'compiled_objects': len(results), 'binaries': []}
    for comp in COMPONENTS:
        objs = [str(r[3]) for r in sorted(results, key=lambda x: x[1]) if r[0] == comp]
        binary = bindir / comp
        cmd = [
            'g++', '-pthread', *objs, str(archive), *libs,
            '-lboost_thread', '-lboost_system', '-lboost_chrono',
            '-lboost_filesystem', '-lboost_regex', '-lboost_serialization',
            '-ldl', '-lz', '-lrt', '-o', str(binary),
        ]
        r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='replace')
        (logdir / f'{comp}.link.log').write_text(r.stdout, encoding='utf-8')
        if r.returncode != 0:
            print(f'LINK FAILED: {comp}\n{r.stdout[:2000]}', flush=True)
            raise SystemExit(1)
        manifest['binaries'].append({
            'component': comp,
            'path': str(binary),
            'bytes': binary.stat().st_size,
            'sha256': digest(binary),
        })
        print(f'LINK PASS {comp} ({binary.stat().st_size} bytes)', flush=True)

    manifest['elapsed_sec'] = round(time.time() - t0, 2)
    (out / 'build_manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    print(f'ALL {len(COMPONENTS)} BINARIES BUILT in {manifest["elapsed_sec"]}s', flush=True)


if __name__ == '__main__':
    main()
