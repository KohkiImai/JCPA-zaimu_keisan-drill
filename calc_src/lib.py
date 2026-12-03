# カード定義用の小さなライブラリ
# 使い方: from lib import *; R("R8-1"); C(q, cat, title, ctx, ask, expl, ch, V=..., unit=..., final=...)
import re, json
from decimal import Decimal, ROUND_HALF_UP

CARDS = []
_state = {"r": None, "n": 0, "common": {}}

def R(r):
    _state["r"] = r; _state["n"] = 0

def COMMON(q, text):
    _state["common"][(_state["r"], q)] = text

def num(x, nd=0):
    d = Decimal(str(x)).quantize(Decimal(1) if nd == 0 else Decimal(1).scaleb(-nd), rounding=ROUND_HALF_UP)
    s = f"{d:,.{nd}f}"
    return s

def fmtv(x, unit, nd):
    if unit == "%":
        return num(x * 100, 1 if nd == 0 else nd) + "%"
    t = num(abs(x), nd)
    neg = Decimal(str(x)).quantize(Decimal(1) if nd == 0 else Decimal(1).scaleb(-nd), rounding=ROUND_HALF_UP) < 0
    return ("△" if neg else "") + t + unit

def to_py(f):
    f = f.replace("^", "**").replace("×", "*").replace("÷", "/").replace("−", "-").replace("－", "-").replace("＋", "+")
    f = re.sub(r"(\d+(?:\.\d+)?)%", r"(\1/100)", f)
    return f

def ev(f, V):
    env = {k: (v[0] if isinstance(v, tuple) else v) for k, v in V.items()}
    env["max"] = max; env["min"] = min
    return eval(to_py(f), {"__builtins__": {}}, env)

def C(q, cat, title, ctx, ask, expl, ch, V=None, unit="千円", nd=0, final=None, judge=False):
    """ch: 先頭が正解。数式カードは式の文字列、判断カード(judge=True)は文言。
    V: {'A': (値, '表示単位') or 値}。ctx中の {A} が ⟦A|表示⟧ になる。"""
    V = V or {}
    r = _state["r"]
    def disp(k):
        v = V[k]
        if isinstance(v, tuple):
            if len(v) == 3: return v[2]
            val, u = v[0], v[1]
            ndv = 0 if float(val) == int(val) else len(str(val).split(".")[1])
            return num(val, ndv) + u
        return num(v, 0 if float(v) == int(v) else len(str(v).split(".")[1]))
    def sub(t):
        return re.sub(r"\{([A-Z])\}", lambda m: "⟦%s|%s⟧" % (m.group(1), disp(m.group(1))), t)
    out = []
    if judge:
        out = [{"f": c, "v": ""} for c in ch]
    else:
        vals = []
        for f in ch:
            x = ev(f, V)
            vals.append(x)
            out.append({"f": f, "v": fmtv(x, unit, nd)})
        shown = [o["v"] for o in out]
        assert len(set(shown)) == len(shown), f"{r} 問{q} {title}: 選択肢の金額が重複 {shown}"
        if final is not None:
            assert out[0]["v"] == fmtv(final, unit, nd), f"{r} 問{q} {title}: 最終値 {out[0]['v']} != 公表 {fmtv(final, unit, nd)}"
    for k in re.findall(r"\{([A-Z])\}", ctx + ask):
        assert k in V, f"{r} 問{q} {title}: 変数{k}未定義"
    CARDS.append({"id": f"{r}-{q}-{_state['n']}", "r": r, "q": q, "cat": cat, "title": title,
                  "ctx": sub(ctx), "ask": sub(ask), "expl": expl,
                  "common": _state["common"].get((r, q)), "ch": out, "ans": 0, "final": final is not None})
    _state["n"] += 1

def dump(path):
    for c in CARDS: c.pop("final", None)
    json.dump(CARDS, open(path, "w", encoding="utf-8"), ensure_ascii=False)
    from collections import Counter
    print(len(CARDS), "cards", dict(Counter(c["q"] for c in CARDS)))

def P(x):
    """パーセント変数: P(4) -> 値0.04、表示 '4%'"""
    return (x / 100, None, f"{x}%")

def Y(x, u="千円"):
    return (x, u)
