import struct
def read_str(path, cnt):
    d=open(path,'rb').read(); o=0
    nrow,nmax=struct.unpack_from('<ii',d,o); o+=8
    rows=[]
    for i in range(nrow):
        idx,=struct.unpack_from('<i',d,o); o+=4; ss=[]
        for k in range(cnt):
            n,=struct.unpack_from('<i',d,o); o+=4
            ss.append(d[o:o+n]); o+=n
        rows.append([idx,ss])
    assert o==len(d),(o,len(d))
    return nmax,rows
def write_str(path, nmax, rows):
    out=bytearray(struct.pack('<ii',len(rows),nmax))
    for idx,ss in rows:
        out+=struct.pack('<i',idx)
        for s in ss: out+=struct.pack('<i',len(s))+s
    open(path,'wb').write(out)
def read_catalog(path):
    d=open(path,'rb').read(); o=0
    n,=struct.unpack_from('<i',d,o); o+=4; items=[]
    while o<len(d):
        it={}
        it['idx'],it['type'],it['cash'],it['mileage'],it['flag']=struct.unpack_from('<5i',d,o); o+=20
        it['enable']=d[o]; o+=1
        l,=struct.unpack_from('<i',d,o); o+=4; it['name']=d[o:o+l]; o+=l
        l,=struct.unpack_from('<i',d,o); o+=4; it['desc']=d[o:o+l]; o+=l
        c,=struct.unpack_from('<i',d,o); o+=4; it['list']=[]
        for k in range(c):
            it['list'].append(struct.unpack_from('<5i',d,o)); o+=20
        it['ref'],=struct.unpack_from('<i',d,o); o+=4
        items.append(it)
    assert o==len(d),(o,len(d))
    return n,items
def write_catalog(path, n, items):
    out=bytearray(struct.pack('<i',n))
    for it in items:
        out+=struct.pack('<5i',it['idx'],it['type'],it['cash'],it['mileage'],it['flag'])+bytes([it['enable']])
        out+=struct.pack('<i',len(it['name']))+it['name']
        out+=struct.pack('<i',len(it['desc']))+it['desc']
        out+=struct.pack('<i',len(it['list']))
        for e in it['list']: out+=struct.pack('<5i',*e)
        out+=struct.pack('<i',it['ref'])
    open(path,'wb').write(out)
