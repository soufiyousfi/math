# -*- coding: utf-8 -*-
"""Builds <L>/t1/molakhas.html: printable term-1 summary with rules, figures, worked examples and simple proofs
(v2 2026-12-02, his ask «الملخص ناقص … اثراؤه برسومات وقوانين وامثلة تطبيقية وبراهين بسيطة»). Run from repo root."""
import re, html, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import molakhas_figs as F
from molakhas_data import D
LV = {'1m': 'السنة الأولى متوسط', '2m': 'السنة الثانية متوسط', '3m': 'السنة الثالثة متوسط', '4m': 'السنة الرابعة متوسط'}
def fr(s):
    s = re.sub(r'\^\{([^{}|]*)\}', r'<sup>\1</sup>', s); s = re.sub(r'\^(\w)', r'<sup>\1</sup>', s)
    while re.search(r'\{([^{}|]*)\|([^{}]*)\}', s):
        s = re.sub(r'\{([^{}|]*)\|([^{}]*)\}', r'<span class="fr"><span>\1</span><span>\2</span></span>', s)
    return s
def sq(s):  # √[x] or √12 / √a -> root with a bar over the radicand
    s = re.sub(r'√\[([^\[\]]*)\]', lambda m: f'<span class="sq{" big" if "class=\"fr\"" in m.group(1) else ""}"><span class="rs">√</span><span class="rad">{m.group(1)}</span></span>', s)
    return re.sub(r'√(\d+|[a-zA-Z])(?![\w<])', r'<span class="sq">√<span class="rad">\1</span></span>', s)
def segs(s):  # cut a formula after each top-level "=" so it can only wrap there, in LTR order
    out, cur, d, i = [], '', 0, 0
    while i < len(s):
        c = s[i]
        d += c in '{[(' ; d -= c in '}])'
        if d == 0 and s.startswith(' = ', i): out.append(cur + ' ='); cur = ''; i += 3; continue
        cur += c; i += 1
    out.append(cur)
    return ' '.join(f'<span class="sg">{sq(fr(x))}</span>' for x in out)
def mk(t):
    t = html.escape(t, quote=False)
    return re.sub(r'\$([^$]+)\$', lambda m: '<bdi dir="ltr" class="m">' + segs(m.group(1)) + '</bdi>', t)
def line(t):
    whole = re.fullmatch(r'\$[^$]+\$', t.strip()) is not None
    return f'<div class="ln{" c" if whole else ""}">{mk(t)}</div>'
def block(b):
    k = b[0]
    if k == 'r': return f'<div class="rule"><span class="tag">قاعدة</span>{mk(b[1])}' + ''.join(f'<div class="ln c f">{mk(x)}</div>' for x in (b[2] if len(b) > 2 else [])) + '</div>'
    if k == 'w': return f'<div class="warn"><span class="tag">انتبه</span>{mk(b[1])}' + ''.join(f'<div class="ln c">{mk(x)}</div>' for x in (b[2] if len(b) > 2 else [])) + '</div>'
    if k == 'f':  # wrap Latin names of the caption ((AB), [AB], (MN) // (BC), A', AÔB …) so RTL does not mirror them
        cap = b[2] if '$' in b[2] else re.sub(r"[\[\(][A-Za-zΔ0-9']+[\]\)](?:\s*(?://|⊥)\s*[\[\(][A-Za-zΔ0-9']+[\]\)])?", lambda m: '$' + m.group(0) + '$', b[2])
        return f'<figure>{getattr(F, b[1])()}<figcaption>{mk(cap)}</figcaption></figure>'
    if k == 'v': return f'<pre class="v" dir="ltr">{html.escape(b[1])}</pre>'
    cls, tag = ('ex', 'مثال') if k == 'e' else ('pr', 'برهان بسيط')
    head = f'<div class="bh"><span class="tag">{tag}</span>{mk(b[1])}</div>' if b[1] else ''
    return f'<div class="{cls}">{head}{"".join(line(x) for x in b[2])}</div>' if (head or b[2]) else ''
CSS = '''body{margin:0;background:#f4f6fa;color:#1d2433;font-family:Tahoma,"Segoe UI",Arial,sans-serif;font-size:17px;line-height:1.75}
header{background:linear-gradient(135deg,#0b4f8a,#0f766e);color:#fff;padding:12px 16px;border-bottom:5px solid #facc15;text-align:center}
header .sc{font-size:.8rem}header h1{margin:3px 0;font-size:1.35rem}main{max-width:820px;margin:0 auto;padding:12px 16px 24px}
.card{background:#fff;border-radius:12px;border:1px solid #e3e8f0;border-top:5px solid #0b4f8a;padding:10px 14px;margin:0 0 14px}
.card h2{margin:0 0 8px;font-size:1.15rem;color:#0b4f8a}
.tag{display:inline-block;font-size:.75rem;font-weight:800;border-radius:999px;padding:0 9px;margin-left:6px;color:#fff;vertical-align:middle}
.rule{background:#eff6ff;border-right:4px solid #1d4ed8;border-radius:8px;padding:6px 10px;margin:8px 0;font-weight:700}.rule .tag{background:#1d4ed8}
.ex{background:#fffbeb;border-right:4px solid #d97706;border-radius:8px;padding:6px 10px;margin:8px 0}.ex .tag{background:#d97706}
.pr{background:#f0fdf4;border-right:4px solid #15803d;border-radius:8px;padding:6px 10px;margin:8px 0}.pr .tag{background:#15803d}
.warn{background:#fef2f2;border-right:4px solid #b91c1c;border-radius:8px;padding:6px 10px;margin:8px 0}.warn .tag{background:#b91c1c}
.bh{font-weight:700;margin-bottom:2px}.ln{margin:3px 0}.ln.c{text-align:center}
figure{margin:8px 0;text-align:center}figure svg{max-width:100%;height:auto}figcaption{font-size:.88rem;color:#5b6474}
pre.v{font-family:"Courier New",monospace;font-size:1.05rem;line-height:1.3;background:#fffbeb;border-radius:8px;padding:6px 14px;margin:0 0 8px;display:table;margin-inline:auto}
.m{font-family:"Cambria Math","DejaVu Serif","Times New Roman",serif;font-size:1.05em}
.m{display:inline-block;max-width:100%;vertical-align:middle;text-align:left}.ln.c .m{text-align:center}.sg{white-space:nowrap}
.rule .f{font-weight:400;font-size:1.05em;margin:4px 0}.sq{white-space:nowrap}.sq.big{display:inline-flex;align-items:stretch;vertical-align:middle}.sq.big .rs{font-size:2.1em;line-height:1;transform:scaleX(.7);margin-left:-2px}.sq.big .rad{display:inline-block;padding:3px 2px 0}.rad{border-top:1.5px solid currentColor;padding:0 2px;margin-left:1px}
.fr{display:inline-flex;flex-direction:column;vertical-align:middle;text-align:center;margin:0 2px;line-height:1.2}
.fr>span:first-child{border-bottom:1.5px solid currentColor;padding:0 3px}.fr>span:last-child{padding:0 3px}
sup{font-size:.7em}
.pr0{text-align:center;margin:6px 0 12px}.pr0 a,.pr0 button{font:inherit;font-weight:800;color:#fff;background:#0b4f8a;border:0;border-radius:10px;padding:7px 14px;text-decoration:none;cursor:pointer;margin:2px;display:inline-block}
@media print{body{background:#fff;font-size:12px;line-height:1.5}.pr0{display:none}header{border-bottom:2px solid #000;background:#fff;color:#000;padding:4px}
.card{border:1px solid #999;border-top:3px solid #000;margin:0 0 8px;padding:4px 10px}.rule,.ex,.pr,.warn,figure{break-inside:avoid}figure svg{max-height:130px;width:auto}@page{size:A4;margin:9mm}}'''
for L, secs in D.items():
    b = ''.join(f'<section class="card"><h2>{h}</h2>' + ''.join(block(x) for x in items) + '</section>' for h, items in secs)
    open(f'{L}/t1/molakhas.html', 'w', encoding='utf-8').write(f'''<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>ملخص دروس الفصل الأول ({LV[L]})</title><meta name="description" content="ملخص دروس الفصل الأول: القواعد، رسومات، أمثلة محلولة وبراهين بسيطة، قابل للطباعة.">
<meta property="og:type" content="website"><meta property="og:title" content="ملخص دروس الفصل الأول ({LV[L]})"><meta property="og:image" content="https://soufiyousfi.github.io/math/cover.png">
<style>{CSS}</style></head><body><header><div class="sc">متوسطة محمد العربي بن مهيدي، وادي فراغة، قالمة — الأستاذ: يوسفي السوفي</div><h1>📄 ملخص دروس الفصل الأول</h1><div>{LV[L]}</div></header>
<main><div class="pr0"><button onclick="window.print()">🖨️ اطبع الملخص</button><a href="muraja3a.html">🧭 مسار المراجعة</a><a href="../kharait/index.html">🧠 الخرائط الذهنية</a></div>{b}</main></body></html>''')
