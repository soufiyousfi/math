# -*- coding: utf-8 -*-
"""Builds the mind maps «🧠 الخرائط الذهنية»: <L>/kharait/index.html (one hub per level) and <L>/kharait/m<N>.html
(one map per sequence). Content: tools/kharait_data.py. Run from repo root: python3 tools/gen_kharait.py (2026-12-31)."""
import re, html, sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kharait_data import M
LV = {'1m': 'السنة الأولى متوسط', '2m': 'السنة الثانية متوسط', '3m': 'السنة الثالثة متوسط', '4m': 'السنة الرابعة متوسط'}
TERM = {'t1': 'الفصل الأول', 't2': 'الفصل الثاني', 't3': 'الفصل الثالث'}
COL = ['#1d4ed8', '#b45309', '#15803d', '#be185d', '#7c3aed', '#0e7490']
SITE = 'https://soufiyousfi.github.io/math/'

def fr(s):
    s = re.sub(r'⦅([^⦅⦆;]*);([^⦅⦆]*)⦆', r'<span class="cv"><span>\1</span><span>\2</span></span>', s)
    s = re.sub(r'⟨([^⟨⟩]*)⟩', r'<span class="vec">\1</span>', s)
    s = re.sub(r'\^\{([^{}|]*)\}', r'<sup>\1</sup>', s); s = re.sub(r'\^(\w)', r'<sup>\1</sup>', s)
    s = re.sub(r'_\{([^{}|]*)\}', r'<sub>\1</sub>', s)
    while re.search(r'\{([^{}|]*)\|([^{}]*)\}', s):
        s = re.sub(r'\{([^{}|]*)\|([^{}]*)\}', r'<span class="fr"><span>\1</span><span>\2</span></span>', s)
    return s
def sq(s):
    s = re.sub(r'√\[([^\[\]]*)\]', lambda m: f'<span class="sq"><span class="rs">√</span><span class="rad">{m.group(1)}</span></span>', s)
    return re.sub(r'√(\d+|[a-zA-Z])(?![\w<])', r'<span class="sq">√<span class="rad">\1</span></span>', s)
def segs(s):  # wrap only after a top-level "=" or ";"
    out, cur, d, i = [], '', 0, 0
    while i < len(s):
        c = s[i]; d += c in '{[(⟨'; d -= c in '}])⟩'
        if d == 0 and s.startswith(' = ', i): out.append(cur + ' ='); cur = ''; i += 3; continue
        if d == 0 and s.startswith(' ؛ ', i): out.append(cur + ' ؛'); cur = ''; i += 3; continue
        cur += c; i += 1
    out.append(cur)
    return ' '.join(f'<span class="sg">{sq(fr(x))}</span>' for x in out)
def mk(t):
    t = html.escape(t, quote=False)
    return re.sub(r'\$([^$]+)\$', lambda m: '<bdi dir="ltr" class="m">' + segs(m.group(1)) + '</bdi>', t)
def plain(t):
    t = re.sub(r'⦅([^⦅⦆;]*);([^⦅⦆]*)⦆', r'(\1 ;\2)', t)
    t = re.sub(r'\{([^{}|]*)\|([^{}]*)\}', r'\1/\2', t); t = re.sub(r'[$⟨⟩\[\]]|\^\{|_\{|[{}]', '', t)
    return html.escape(t)

CSS = '''*{box-sizing:border-box}body{margin:0;background:#f4f6fa;color:#1d2433;font-family:Tahoma,"Segoe UI",Arial,sans-serif;font-size:17px;line-height:1.65}
header{background:linear-gradient(135deg,#0b4f8a,#0f766e);color:#fff;padding:12px 16px;border-bottom:5px solid #facc15;text-align:center}
header .sc{font-size:.8rem;opacity:.92}header h1{margin:3px 0;font-size:1.3rem}header .lv{font-size:.9rem}
main{max-width:1100px;margin:0 auto;padding:12px 14px 26px}
.top{text-align:center;margin:4px 0 12px}.top a,.top button{font:inherit;font-weight:800;font-size:.92rem;color:#fff;background:#0b4f8a;border:0;border-radius:10px;padding:7px 13px;text-decoration:none;cursor:pointer;margin:2px;display:inline-block}
.top a.alt{background:#0f766e}.hint{font-size:.85rem;color:#5b6474;text-align:center;margin:0 0 10px}
.map{position:relative}
svg.wires{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;overflow:visible}
.core{position:relative;z-index:1;margin:0 auto 14px;max-width:340px;text-align:center;background:linear-gradient(135deg,#0b4f8a,#0f766e);color:#fff;border-radius:999px;padding:14px 22px;box-shadow:0 3px 10px rgba(11,79,138,.3);border:4px solid #facc15}
.core b{display:block;font-size:.82rem;opacity:.9}.core span{font-size:1.12rem;font-weight:900;line-height:1.45}
.brs{position:relative;z-index:1;border-right:4px solid #cbd5e1;margin-right:16px;padding-right:14px;display:grid;gap:10px}
.br{position:relative;background:#fff;border-radius:14px;border:2px solid var(--c);box-shadow:0 1px 4px rgba(0,0,0,.06)}
.brs>.br::before{content:"";position:absolute;right:-20px;top:22px;width:18px;border-top:4px solid #cbd5e1}
.br summary{list-style:none;cursor:pointer;display:flex;align-items:center;gap:8px;padding:8px 10px;font-weight:900;color:var(--c)}
.br summary::-webkit-details-marker{display:none}
.br summary i{font-style:normal;flex:none;width:28px;height:28px;border-radius:50%;background:var(--c);color:#fff;display:grid;place-items:center;font-size:.9rem}
.br summary em{font-style:normal;margin-right:auto;font-size:.8rem;color:#94a3b8}.br[open] summary em{transform:rotate(180deg)}
.bd{padding:0 12px 10px}.bd .id{margin:2px 0;font-weight:700}
.bd .ex{background:#fffbeb;border-right:4px solid #d97706;border-radius:8px;padding:4px 9px;margin:6px 0 4px;font-size:.95rem}
.bd .ex b{color:#b45309;font-size:.8rem;margin-left:4px}
.bd a{font-size:.85rem;font-weight:800;color:#0b4f8a;text-decoration:none}
.links{background:#fff;border:2px dashed #0f766e;border-radius:14px;padding:8px 14px;margin:16px 0 0}
.links h2{margin:0 0 4px;font-size:1rem;color:#0f766e}.links ul{margin:0;padding-right:20px}.links li{margin:3px 0}
.m{font-family:"Cambria Math","DejaVu Serif","Times New Roman",serif;display:inline-block;max-width:100%;vertical-align:middle;text-align:left}.sg{white-space:nowrap}
.cv{display:inline-flex;flex-direction:column;vertical-align:middle;text-align:center;margin:0 3px;padding:0 5px;line-height:1.2;border-left:1.5px solid;border-right:1.5px solid;border-radius:9px}
.fr{display:inline-flex;flex-direction:column;vertical-align:middle;text-align:center;margin:0 2px;line-height:1.15}
.fr>span:first-child{border-bottom:1.5px solid currentColor;padding:0 3px}.fr>span:last-child{padding:0 3px}
.sq{white-space:nowrap}.rad{border-top:1.5px solid currentColor;padding:0 2px;margin-left:1px}sup,sub{font-size:.7em}
.vec{display:inline-block;position:relative;padding-top:.35em}.vec::before{content:"→";position:absolute;top:-.55em;left:0;right:0;text-align:center;font-size:.8em}
@media (min-width:860px){
 .map{display:grid;grid-template-columns:1fr minmax(220px,300px) 1fr;gap:16px 34px;align-items:center}
 .core{grid-column:2;margin:0;align-self:center}
 .brs{display:contents}.brs>.br::before{display:none}
 .br.R{grid-column:1}.br.L{grid-column:3}
}
.cards{display:grid;gap:12px;grid-template-columns:repeat(auto-fill,minmax(250px,1fr))}
.card{display:block;background:#fff;border-radius:14px;border:1px solid #e3e8f0;border-top:5px solid #0b4f8a;padding:10px 14px;color:inherit;text-decoration:none;box-shadow:0 1px 4px rgba(0,0,0,.05)}
.card h2{margin:0 0 4px;font-size:1.05rem;color:#0b4f8a}.card .tm{font-size:.78rem;color:#fff;background:#0f766e;border-radius:999px;padding:0 8px}
.card ul{margin:6px 0 0;padding-right:18px;font-size:.9rem;color:#475569}
@media print{body{background:#fff;font-size:12.5px;line-height:1.45}header{background:#fff;color:#000;border-bottom:2px solid #000;padding:2px}header h1{font-size:14px}
 .top,.hint,.bd a,.br summary em{display:none}main{padding:0;max-width:none}
 .map{display:grid;grid-template-columns:1fr 170px 1fr;gap:8px 22px;align-items:center}.core{grid-column:2;margin:0;padding:8px 10px;box-shadow:none}svg.wires{display:none}.br.R::after,.br.L::after{content:"";position:absolute;top:50%;width:22px;border-top:3px solid var(--c)}.br.R::after{left:-24px}.br.L::after{right:-24px}.core span{font-size:12px}
 .brs{display:contents}.brs>.br::before{display:none}.br.R{grid-column:1}.br.L{grid-column:3}.br{break-inside:avoid;box-shadow:none}
 .br summary{padding:3px 6px}.br summary i{width:20px;height:20px}.bd{padding:0 7px 4px}.links{margin-top:8px;padding:4px 10px}
 @page{size:A4 landscape;margin:7mm}}'''

JS = '''<script>(function(){
var map=document.querySelector('.map');if(!map)return;var NS='http://www.w3.org/2000/svg';
function wide(){return matchMedia('(min-width:860px)').matches||matchMedia('print').matches}
function draw(){var old=map.querySelector('svg.wires');if(old)old.remove();if(!wide())return;
 var s=document.createElementNS(NS,'svg');s.setAttribute('class','wires');var m=map.getBoundingClientRect(),c=map.querySelector('.core').getBoundingClientRect();
 var cy=c.top+c.height/2-m.top;
 map.querySelectorAll('.br').forEach(function(b){var r=b.getBoundingClientRect(),R=b.classList.contains('R');
  var x1=(R?r.left:r.right)-m.left,y1=r.top+Math.min(r.height/2,24)-m.top,x2=(R?c.right:c.left)-m.left-(R?6:-6),mx=(x1+x2)/2;
  var p=document.createElementNS(NS,'path');p.setAttribute('d','M'+x1+','+y1+' C'+mx+','+y1+' '+mx+','+cy+' '+x2+','+cy);
  p.setAttribute('fill','none');p.setAttribute('stroke',getComputedStyle(b).getPropertyValue('--c'));p.setAttribute('stroke-width','3');p.setAttribute('stroke-linecap','round');s.appendChild(p)});
 map.insertBefore(s,map.firstChild)}
function openAll(v){document.querySelectorAll('details.br').forEach(function(d){if(v)d.dataset.was=d.open?'1':'';d.open=v?true:!!d.dataset.was})}
if(wide())openAll(true);
addEventListener('load',draw);addEventListener('resize',draw);document.addEventListener('toggle',draw,true);
addEventListener('beforeprint',function(){openAll(true)});addEventListener('afterprint',function(){draw()});
window.openAllBr=function(){var any=[].some.call(document.querySelectorAll('details.br'),function(d){return !d.open});document.querySelectorAll('details.br').forEach(function(d){d.open=any});draw()};
})();</script>'''

def head(title, desc, url):
    return f'''<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}"><link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}cover.png">
<style>{CSS}</style></head><body>'''
HDR = lambda h, L: f'<header><div class="sc">متوسطة محمد العربي بن مهيدي، وادي فراغة، قالمة — الأستاذ: يوسفي السوفي</div><h1>{h}</h1><div class="lv">{LV[L]}</div></header>'

def page(L, s):
    n, t = s['n'], s['t']
    brs = []
    for k, (bt, ideas, ex, lk) in enumerate(s['b']):
        c = COL[k % len(COL)]; side = 'R' if k % 2 == 0 else 'L'
        a = f'<a href="../{lk}">📘 تدرّب على هذا المورد (أُتقِن)</a>' if lk and os.path.exists(f'{L}/{lk}') else ''
        brs.append(f'<details class="br {side}" style="--c:{c}"><summary><i>{k + 1}</i><span>{mk(bt)}</span><em>▼</em></summary><div class="bd">'
                   + ''.join(f'<div class="id">{mk(x)}</div>' for x in ideas) + f'<div class="ex"><b>مثال</b>{mk(ex)}</div>{a}</div></details>')
    links = ''.join(f'<li>{mk(x)}</li>' for x in s.get('links', []))
    title = f'الخريطة الذهنية للمقطع {n}: {plain(t)} ({LV[L]})'
    desc = f'خريطة ذهنية للمقطع {n} ({plain(t)}): الموارد، فكرة ومثال لكل مورد، والروابط بينها. قابلة للطباعة.'
    url = f'{SITE}{L}/kharait/m{n}.html'
    return (head(title, desc, url) + HDR(f'🧠 الخريطة الذهنية — المقطع {n}', L) +
            f'<main><div class="top"><button onclick="openAllBr()">🔓 افتح/أغلق كل الفروع</button><button onclick="window.print()">🖨️ اطبع الخريطة</button>'
            f'<a class="alt" href="index.html">🗂️ خرائط المستوى</a>' + (f'<a class="alt" href="../{s["term"]}/molakhas.html">📄 ملخص {TERM[s["term"]]}</a>' if os.path.exists(f'{L}/{s["term"]}/molakhas.html') else '') + '</div>'
            f'<p class="hint">اضغط على فرع لترى فكرته ومثاله. في الوسط عنوان المقطع، وكل فرع مورد من موارده.</p>'
            f'<div class="map"><div class="core" style="grid-row:1/span {(len(s["b"]) + 1) // 2}"><b>المقطع {n}</b><span>{mk(t)}</span></div><div class="brs">{"".join(brs)}</div></div>'
            + (f'<section class="links"><h2>🔗 كيف ترتبط الموارد؟</h2><ul>{links}</ul></section>' if links else '') +
            '</main>' + JS + '</body></html>')

def hub(L, seqs):
    cards = ''.join(f'<a class="card" href="m{s["n"]}.html"><h2>المقطع {s["n"]}: {mk(s["t"])}</h2><span class="tm">{TERM[s["term"]]}</span>'
                    f'<ul>{"".join(f"<li>{mk(b[0])}</li>" for b in s["b"])}</ul></a>' for s in seqs)
    title = f'الخرائط الذهنية لكل مقطع ({LV[L]})'
    desc = 'خريطة ذهنية لكل مقطع: موارد المقطع، فكرة ومثال لكل مورد، والروابط بينها، للمراجعة والطباعة.'
    return (head(title, desc, f'{SITE}{L}/kharait/index.html') + HDR('🧠 الخرائط الذهنية لكل مقطع', L) +
            '<main><div class="top">' + ''.join(f'<a class="alt" href="../{t}/muraja3a.html">🧭 مراجعة {TERM[t]}</a>' for t in TERM if os.path.exists(f'{L}/{t}/muraja3a.html')) + '</div>'
            f'<p class="hint">اختر مقطعا: تفتح خريطته الذهنية. راجع بها قبل الفرض أو الاختبار، واطبعها في ورقة واحدة.</p><div class="cards">{cards}</div></main></body></html>')

if __name__ == '__main__':
    for L, seqs in M.items():
        os.makedirs(f'{L}/kharait', exist_ok=True)
        for s in seqs:
            open(f'{L}/kharait/m{s["n"]}.html', 'w', encoding='utf-8').write(page(L, s))
        open(f'{L}/kharait/index.html', 'w', encoding='utf-8').write(hub(L, seqs))
        print(L, len(seqs), 'maps')
