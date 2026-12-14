import sys,json,re,struct; sys.path.insert(0,'/home/user/thshop')
from lodlib import read_str, write_str
from dbtab import table
def isth(s): return any('\u0e00'<=c<='\u0e7f' for c in s)
def ok(s): return bool(s) and isth(s) and not s.startswith('t_')
def isen(s): return bool(s.strip()) and not isth(s) and bool(re.search('[A-Za-z]{2,}',s))
def fmt(s): return re.findall(r'%[-+ #0-9.]*[a-zA-Z]',s)
def L(p,c):
    n,r=read_str(p,c); return n,{x[0]:[y.decode('cp874','replace') for y in x[1]] for x in r}
def old_simple(p,hdr):
    b=open(p,'rb').read(); o=hdr; d={}
    while o+8<=len(b):
        i,l=struct.unpack_from('<II',b,o)
        if l>5000: break
        d[i]=b[o+8:o+8+l].decode('cp874','replace'); o+=8+l
    return d
CL='/home/user/client_overlay/FamHawaii_Client_ALL/2_ใส่ในโฟลเดอร์เกม/Local/th/String/strClient_th.lod'
