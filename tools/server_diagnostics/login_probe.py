#!/usr/bin/env python3
"""Exercise the actual SEED-256/CRC login protocol against an isolated test server.

No live endpoints or credentials are used. A player-list packet is login-stage
success only; it does not establish an actual Windows session or game entry.
"""
import argparse
import socket
import struct
import subprocess
import zlib
from server_list import parse_player_num

parser = argparse.ArgumentParser()
parser.add_argument('--helper', required=True)
parser.add_argument('--port', type=int, default=4001)
a = parser.parse_args()
types = dict(line.split('=', 1) for line in subprocess.check_output([a.helper, 'types'], text=True).splitlines())
types = {key:int(value) for key,value in types.items()}

def crypt(data, mode):
    return subprocess.run([a.helper, mode], input=data, stdout=subprocess.PIPE, check=True).stdout

def exact(sock, size):
    data=b''
    while len(data)<size:
        chunk=sock.recv(size-len(data))
        if not chunk:
            raise EOFError(f'connection closed after {len(data)}/{size} bytes')
        data+=chunk
    return data

def send_login(password, encrypted=True):
    body=struct.pack('<BBBBi65s33s',types['MSG_LOGIN'],0,0,4,20141219,b'test',password.encode('ascii'))
    if encrypted:
        body=crypt(body,'encrypt')
    header=struct.pack('>HIHi',0x0101,0,0,len(body))
    packet=header+body+struct.pack('>I',zlib.crc32(body)&0xffffffff)
    with socket.create_connection(('127.0.0.1',a.port), timeout=15) as sock:
        sock.settimeout(25)
        sock.sendall(packet)
        header=exact(sock,12)
        reliable,seq,ident,size=struct.unpack('>HIHi',header)
        if size < 1 or size > 65536:
            raise ValueError(f'invalid response body length {size}')
        payload=exact(sock,size)
        crc=struct.unpack('>I',exact(sock,4))[0]
        if (zlib.crc32(payload)&0xffffffff) != crc:
            raise ValueError('response CRC mismatch')
        decoded=crypt(payload,'decrypt')
        return decoded

sample=bytes(range(106))
assert crypt(crypt(sample,'encrypt'),'decrypt') == sample, 'SEED roundtrip failed'
assert crypt(sample,'encrypt')[-10:] == sample[-10:], 'partial block handling differs from upstream'
print('SEED block roundtrip: PASS; trailing partial block unchanged', flush=True)
for label, password, encrypted in [('plaintext control','1234',False),('bad password','wrong-password',True),('valid test account','1234',True)]:
    result=send_login(password,encrypted)
    typ=result[0]
    fail=result[1] if typ == types['MSG_FAIL'] and len(result)>1 else None
    print(f'{label}: message_type={typ} fail_code={fail} bytes={len(result)} crc=PASS',flush=True)
    if label == 'plaintext control':
        if typ != types['MSG_FAIL'] or fail != types['MSG_FAIL_LOGIN_SERVER']:
            raise SystemExit('Unexpected plaintext control reply')
    elif label == 'bad password':
        if typ != types['MSG_FAIL'] or fail != types['MSG_FAIL_LOGINSERV_WRONG_PASSWORD']:
            raise SystemExit('Bad-password rejection was not the expected result')
    elif typ != types['MSG_LOGINSERV_PLAYER']:
        raise SystemExit('Correct credentials did not reach the server-list response')
    else:
        server = parse_player_num(result)
        online = [item for item in server['subservers'] if item['address'] == '127.0.0.1' and item['port'] == 4101]
        print(f'Parsed server list: server={server["server"]} subservers={len(server["subservers"])} configured-loopback-endpoints={len(online)}', flush=True)
        if not online:
            raise SystemExit('Login succeeded but server list has no expected local game endpoint')
print('PASS: isolated login server accepted test account and rejected a bad password; Windows game/login not tested',flush=True)
