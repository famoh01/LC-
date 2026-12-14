import lzma, re, json
raw = lzma.open('/tmp/sq/01_data.sql.xz').read()
s = raw.decode('utf-8', 'surrogateescape')
m = re.search(r'CREATE TABLE `t_item` \((.*?)\n\) ENGINE', s, re.S)
cols = re.findall(r'^\s*`(\w+)`', m.group(1), re.M)
want = ['a_index','a_type_idx','a_subtype_idx','a_enable','a_name','a_name_thai','a_name_usa','a_job_flag','a_level','a_flag']
ci = {c: cols.index(c) for c in want}
items = {}
for line in re.findall(r"INSERT INTO `t_item` VALUES (.*?);\r?\n", s, re.S):
    for tup in re.findall(r"\(((?:'(?:[^'\\]|\\.)*'|null|[^()'])*)\)", line):
        f = [a if a or b != 'null' else None for a, b in re.findall(r"'((?:[^'\\]|\\.)*)'|(null)", tup)]
        if len(f) != len(cols): continue
        d = {c: f[ci[c]] for c in want}
        items[int(d['a_index'])] = d
print(len(cols), len(items))
json.dump(items, open('/home/user/thitem/t_item.json', 'w', encoding='utf-8', errors='surrogateescape'), ensure_ascii=False)
th = [d for d in items.values() if d['a_name_thai']]
print('with thai col:', len(th))
for d in list(items.values())[:6] + th[:3]: print(d['a_index'], repr(d['a_name_thai'])[:40], d['a_name_usa'], d['a_enable'], d['a_type_idx'], d['a_subtype_idx'])
