# Extract single files from a remote ZIP (Google Drive public link) via HTTP Range requests.
# usage: python3 rzip.py OUTDIR suffix1 [suffix2 ...]   (no suffix = list)
import urllib.request,struct,zlib,sys,os
U="https://drive.usercontent.google.com/download?id=1O-8f9nxsFSYHYNf97Su6H9x0w5-c5zfB&export=download&confirm=t"
def get(a,b):
    r=urllib.request.Request(U,headers={'Range':'bytes=%d-%d'%(a,b)})
    with urllib.request.urlopen(r) as f: return f.read(), f.headers.get('Content-Range')
_,cr=get(0,0); size=int(cr.split('/')[1])
tail,_=get(size-70000,size-1)
i=tail.rfind(b'PK\x05\x06'); cd_size,cd_off=struct.unpack('<II',tail[i+12:i+20])
z64=tail.rfind(b'PK\x06\x06')
if cd_off==0xffffffff and z64>=0: cd_size,cd_off=struct.unpack('<QQ',tail[z64+40:z64+56])
cd,_=get(cd_off,cd_off+cd_size-1); ents=[]; p=0
while cd[p:p+4]==b'PK\x01\x02':
    meth=struct.unpack('<H',cd[p+10:p+12])[0]; csz,usz=struct.unpack('<II',cd[p+20:p+28])
    nl,el,cl=struct.unpack('<HHH',cd[p+28:p+34]); off=struct.unpack('<I',cd[p+42:p+46])[0]
    name=cd[p+46:p+46+nl].decode('utf8','replace'); ex=cd[p+46+nl:p+46+nl+el]; q=0
    while q<len(ex):
        hid,hl=struct.unpack('<HH',ex[q:q+4])
        if hid==1:
            v=ex[q+4:q+4+hl]; k=0
            if usz==0xffffffff: usz=struct.unpack('<Q',v[k:k+8])[0];k+=8
            if csz==0xffffffff: csz=struct.unpack('<Q',v[k:k+8])[0];k+=8
            if off==0xffffffff: off=struct.unpack('<Q',v[k:k+8])[0];k+=8
        q+=4+hl
    ents.append((name,meth,csz,usz,off)); p+=46+nl+el+cl
out=sys.argv[1] if len(sys.argv)>1 else None; want=sys.argv[2:]
if not want:
    for e in ents: print(e[0],e[3])
    sys.exit()
for name,meth,csz,usz,off in ents:
    if any(name.endswith(w) for w in want):
        h,_=get(off,off+29); nl,el=struct.unpack('<HH',h[26:30])
        data,_=get(off+30+nl+el,off+30+nl+el+csz-1)
        if meth==8: data=zlib.decompress(data,-15)
        open(os.path.join(out,name.split('/')[-1]),'wb').write(data); print('got',name,len(data))
