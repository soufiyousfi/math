# -*- coding: utf-8 -*-
"""Builds <L>/t1/muraja3a.html «مسار مراجعة الاختبار» from the existing itqan / fahm / ikhtibar pages (2026-12-02). Run from repo root."""
import re, os, html, json
LV = {'1m': 'السنة الأولى متوسط', '2m': 'السنة الثانية متوسط', '3m': 'السنة الثالثة متوسط', '4m': 'السنة الرابعة متوسط'}
def title(p):
    t = re.search(r'<title>([^<]*)', open(p, encoding='utf-8').read()).group(1).strip()
    t = re.sub(r'\s*\([^)]*متوسط\)\s*$', '', t); t = re.sub(r'^(أُتقِن|افهم دروسي)\s*:\s*', '', t)
    return html.escape(t)
def listing(L, d, pre):
    out = {}
    for f in sorted(os.listdir(f'{L}/t1/{d}')):
        m = re.match(pre + r'-m(\d)', f)
        if m and f.endswith('.html'): out.setdefault(m.group(1), []).append((f'{d}/{f}', title(f'{L}/t1/{d}/{f}')))
    return out
CSS = '''
:root{--ink:#1d2433;--mut:#5b6474;--edge:#0b4f8a;--bg:#f4f6fa}*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font-family:Tahoma,"Segoe UI",Arial,sans-serif;font-size:18px;line-height:1.7}
header{background:linear-gradient(135deg,#0b4f8a,#0f766e);color:#fff;padding:14px 16px 16px;border-bottom:5px solid #facc15;text-align:center}
header .sc{font-size:.8rem;opacity:.9}header h1{margin:4px 0 2px;font-size:1.45rem}header p{margin:0;font-size:.9rem}
main{max-width:760px;margin:0 auto;padding:14px 16px 30px}
.card{background:#fff;border-radius:14px;border:1px solid #e3e8f0;border-top:5px solid var(--edge);padding:12px 14px;margin:0 0 14px;box-shadow:0 1px 4px rgba(0,0,0,.05)}
.card h2{margin:0 0 4px;font-size:1.15rem;color:var(--edge)}.card h3{margin:10px 0 2px;font-size:.95rem;color:var(--mut)}
.day{border-top-color:#d97706}.day h2{color:#92400e}
.row{display:flex;align-items:center;gap:10px;padding:7px 0;border-top:1px solid #eef1f6}
.row input{width:22px;height:22px;flex:none;accent-color:#0f766e}
.row a{flex:1;color:var(--ink);text-decoration:none;font-weight:700}.row.done a{color:#7a8496;text-decoration:line-through}
.bar{height:12px;background:#e8edf4;border-radius:99px;overflow:hidden;margin:6px 0}.bar i{display:block;height:100%;background:#16a34a;width:0}
.note{font-size:.88rem;color:var(--mut);margin:6px 0 0}ul{margin:6px 0;padding-right:20px}li{margin:2px 0}
'''
JS = '''(function(){var K='muraja3a_%(L)s',s={};try{s=JSON.parse(localStorage.getItem(K)||'{}')}catch(e){}
var cs=[].slice.call(document.querySelectorAll('input[data-k]'));
function draw(){var n=0;cs.forEach(function(c){c.checked=!!s[c.dataset.k];c.parentNode.classList.toggle('done',c.checked);if(c.checked)n++});
document.getElementById('pb').style.width=(100*n/cs.length)+'%%';document.getElementById('pt').textContent=n+' من '+cs.length}
var ed=document.getElementById('ed'),pl=document.getElementById('pl');
function plan(){var v=ed.value;try{localStorage.setItem(K+'_d',v)}catch(e){}if(!v){pl.innerHTML='<li>اختر تاريخ اختبارك لتظهر خطتك يومًا بيوم.</li>';return}
var t=new Date();t.setHours(0,0,0,0);var n=Math.round((new Date(v+'T00:00:00')-t)/864e5);
if(n<1){pl.innerHTML='<li>اختبارك اليوم أو مضى: راجع أخطاءك فقط وبالتوفيق.</li>';return}
var T=SEQS.map(function(x){return x+': الملخص ← افهم دروسي ← تمارين أُتقن'}).concat(['نموذج اختبار في ساعتين دون حاسبة، ثم التصحيح','إعادة التمارين التي أخطأت فيها، ونموذج ثانٍ إن بقي وقت']);
var D=[];for(var i=0;i<n;i++)D.push([]);if(n>=T.length){var X=T.slice(0,-1);while(X.length<n-1)X.push('نموذج اختبار آخر ثم تصحيحه');X.push(T[T.length-1]);D=X.map(function(x){return [x]})}
else{for(var i=0;i<T.length;i++)D[Math.floor(i*n/T.length)].push(T[i])}
pl.innerHTML=D.map(function(d,i){var x=new Date(t.getTime()+i*864e5);return '<li><b>'+(i===n-1?'اليوم الأخير':'اليوم '+(i+1))+' ('+x.getDate()+'/'+(x.getMonth()+1)+')</b>: '+d.join('، ثم ')+'</li>'}).join('')}
try{ed.value=localStorage.getItem(K+'_d')||''}catch(e){}ed.addEventListener('change',plan);plan();
cs.forEach(function(c){c.addEventListener('change',function(){s[c.dataset.k]=c.checked?1:0;try{localStorage.setItem(K,JSON.stringify(s))}catch(e){}draw()})});draw()})();'''
def row(k, url, t, pre=''): return f'<label class="row"><input type="checkbox" data-k="{k}"><a href="{url}">{pre}{t}</a></label>'
def build(L):
    it, fh = listing(L, 'dars', 'itqan'), listing(L, 'dars', 'itqan') and listing(L, 'fahm', 'fahm')
    ex = sorted(f for f in os.listdir(f'{L}/t1/ikhtibar') if f.startswith('ikhtibar-'))
    ms = sorted(set(it) | set(fh)); body = []
    how = ('<section class="card"><h2>🛠️ كيف تبني خطتك؟</h2><ol>'
      '<li><b>احسب الأيام الباقية</b> حتى اختبار الرياضيات (لا تحسب يوم الاختبار نفسه).</li>'
      '<li><b>رتّب المقاطع</b>: الخطة أدناه تتبع ترتيب المقاطع، فإن كان أحدها أصعب عليك فقدّمه إلى اليوم الأول، لأن ذهنك يكون أنشط في البداية.</li>'
      '<li><b>في كل يوم مقطع واحد</b> بهذا الترتيب: اقرأ <a href="molakhas.html">الملخص</a> ← افهم الدرس في «افهم دروسي» ← حلّ تمارين «أُتقن» ← اكتب أخطاءك في كراس.</li>'
      '<li><b>بعد المقاطع</b>: حلّ نموذج اختبار في ساعتين دون حاسبة، ثم صحّحه بنفسك من الحل.</li>'
      '<li><b>اليوم الأخير</b>: أعد التمارين التي أخطأت فيها فقط، ونم باكرًا.</li></ol>'
      '<p class="note">لا يكفي الوقت؟ اجمع مقطعين في يوم واحد، واحتفظ دائمًا بنموذج اختبار واحد على الأقل.</p></section>')
    seqs = json.dumps([f'المقطع {m}' for m in ms], ensure_ascii=False)
    plan = ('<section class="card day"><h2>🧭 خطتي حسب تاريخ اختباري</h2>'
      '<label style="display:block;font-weight:700">تاريخ اختبار الرياضيات: <input type="date" id="ed" style="font:inherit;padding:4px 8px;border:1px solid #cbd5e1;border-radius:8px"></label>'
      '<ul id="pl"></ul><div class="bar"><i id="pb"></i></div><div class="note">أنجزت: <b id="pt"></b></div></section>')
    body.append(how); body.append(plan)
    body.append(f'<script>var SEQS={seqs};</script>')
    for m in ms:
        s = f'<section class="card"><h2>المقطع {m}</h2>'
        if m in it: s += '<h3>أُتقن الدرس (تمارين مدرّجة)</h3>' + ''.join(row(f'i{m}{j}', u, t) for j, (u, t) in enumerate(it[m]))
        if m in fh: s += '<h3>افهم دروسي (لماذا القاعدة صحيحة)</h3>' + ''.join(row(f'f{m}{j}', u, t) for j, (u, t) in enumerate(fh[m]))
        body.append(s + '</section>')
    s = '<section class="card day"><h2>📝 نماذج الاختبار</h2><p class="note">ابدأ بالنموذج 1، وحلّ كل نموذج في ساعتين دون حاسبة ثم راجع الحل.</p>'
    s += ''.join(row(f'x{j}', f'ikhtibar/{f}', f'النموذج {j+1}') for j, f in enumerate(ex)) + '</section>'
    body.append(s)
    body.append('<section class="card"><h2>نصائح قبل الاختبار</h2><ul><li>أخطاؤك أهم من نجاحاتك: أعد التمارين التي أخطأت فيها.</li><li>اكتب كل خطوة، وعلّل بالخاصية.</li><li>نم باكرًا ليلة الاختبار.</li></ul><p class="note">تُحفظ علاماتك في هذا الهاتف فقط، ولا تُرسل إلى أي مكان.</p></section>')
    page = f'''<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>مسار مراجعة الاختبار ({LV[L]})</title><meta name="description" content="خطة مراجعة لاختبار الفصل الأول: دروس أُتقن وافهم دروسي ونماذج الاختبار، مع علامات إنجاز.">
<meta property="og:type" content="website"><meta property="og:title" content="مسار مراجعة الاختبار ({LV[L]})"><meta property="og:image" content="https://soufiyousfi.github.io/math/cover.png">
<style>{CSS}</style></head><body><header><div class="sc">متوسطة محمد العربي بن مهيدي، وادي فراغة، قالمة — الأستاذ: يوسفي السوفي</div><h1>🧭 مسار مراجعة الاختبار</h1><p>{LV[L]} · اختبار الفصل الأول</p></header>
<main>{''.join(body)}</main><script>{JS % {'L': L}}</script></body></html>'''
    open(f'{L}/t1/muraja3a.html', 'w', encoding='utf-8').write(page)
for L in LV: build(L)
