# 全回のカードJSON（out_*.json）を集め、calc.html に埋め込む
# 使い方: python build.py 元のHTML 出力先のHTML
#   R8-2 のカードは元のHTMLに入っているデータをそのまま使う
import json, re, sys, glob, os
HERE = os.path.dirname(os.path.abspath(__file__))
src = sys.argv[1]; out = sys.argv[2]
s = open(src, encoding="utf-8").read()
m = re.search(r"const DATA=(\[.*?\]);\n", s)
old = json.loads(m.group(1))
keep = [d for d in old if d["r"] == "R8-2"]
order = ["R8-1","R8-2","R7-1","R7-2","R6-1","R6-2","R5-1","R5-2","R4-1","R4-2"]
new = {}
for f in glob.glob(os.path.join(HERE, "out_*.json")):
    for d in json.load(open(f, encoding="utf-8")): new.setdefault(d["r"], []).append(d)
new["R8-2"] = keep
data = [d for r in order for d in new.get(r, [])]
s = s[:m.start()] + "const DATA=" + json.dumps(data, ensure_ascii=False) + ";\n" + s[m.end():]
open(out, "w", encoding="utf-8").write(s)
from collections import Counter
print(len(data), "cards", Counter(d["r"] for d in data))
