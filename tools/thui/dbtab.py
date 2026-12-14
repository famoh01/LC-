import re
_S=None
def _s():
    global _S
    if _S is None: _S=open('/tmp/sq/d.sql','rb').read().decode('utf-8','surrogateescape')
    return _S
def unesc(v):
    if v is None: return ''
    return re.sub(r"\\(.)",lambda m:{'n':'\n','r':'','t':'\t','0':''}.get(m.group(1),m.group(1)),v)
def table(name):
    s=_s()
    m=re.search(r'CREATE TABLE `%s` \((.*?)\n\) ENGINE'%name,s,re.S)
    cols=re.findall(r'^\s*`(\w+)`',m.group(1),re.M)
    out=[]
    for line in re.findall(r"INSERT INTO `%s` VALUES (.*?);\r?\n"%name,s,re.S):
        for tup in re.findall(r"\(((?:'(?:[^'\\]|\\.)*'|null|[^()'])*)\)",line):
            f=[a if a or b!='null' else None for a,b in re.findall(r"'((?:[^'\\]|\\.)*)'|(null)",tup)]
            if len(f)!=len(cols): continue
            out.append({c:unesc(x) for c,x in zip(cols,f)})
    return out
