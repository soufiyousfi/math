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
.go{display:inline-block;font:inherit;font-weight:900;color:#fff;background:#d97706;border:0;border-radius:12px;padding:10px 18px;cursor:pointer;font-size:1.05rem}
.opt{display:block;padding:6px 0;font-weight:700}.opt input{width:20px;height:20px;vertical-align:middle;margin-left:6px;accent-color:#d97706}
#chs{padding-right:26px}#chs label{display:block;font-weight:400}
#gv{position:fixed;inset:0;background:#fff;z-index:50;display:none;flex-direction:column}
#gv .gt{background:#0b4f8a;color:#fff;padding:6px 10px;display:flex;align-items:center;gap:8px;font-size:.9rem}
#gv .gt b{flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}#gv .gt a,#gv .gt button{color:#fff;background:rgba(255,255,255,.18);border:0;border-radius:8px;padding:3px 9px;font:inherit;text-decoration:none;cursor:pointer}
#gv .gp{height:6px;background:#e8edf4}#gv .gp i{display:block;height:100%;background:#facc15;width:0}
#gv iframe{flex:1;border:0;width:100%}
#gv .gb{display:grid;grid-template-columns:repeat(4,1fr);gap:6px;padding:6px;background:#f4f6fa;border-top:1px solid #e3e8f0}
#gv .gb button{font:inherit;font-weight:800;font-size:.9rem;border:0;border-radius:10px;padding:9px 2px;cursor:pointer;color:#fff}
.b1{background:#16a34a}.b2{background:#64748b}.b3{background:#0b4f8a}.b4{background:#b45309}
#gend{flex:1;overflow:auto;padding:20px;text-align:center;display:none}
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
cs.forEach(function(c){c.addEventListener('change',function(){s[c.dataset.k]=c.checked?1:0;try{localStorage.setItem(K,JSON.stringify(s))}catch(e){}draw()})});draw();
var G=null,gv=document.getElementById('gv'),fr=document.getElementById('gf'),GK=K+'_g';
function sv(){try{localStorage.setItem(GK,JSON.stringify(G))}catch(e){}}
try{G=JSON.parse(localStorage.getItem(GK)||'null')}catch(e){}
var bs=document.getElementById('gs');if(G&&G.i<G.q.length){bs.textContent='▶️ أكمل من حيث توقفت ('+(G.i+1)+' من '+G.q.length+')';document.getElementById('gr').hidden=false}
function pick(){var mode=document.querySelector('input[name=gm]:checked').value,auto=mode==='a',q=[];
 var M={},T={};[].forEach.call(document.querySelectorAll('#chs input[name=cm]'),function(c){M[c.value]=c.checked});[].forEach.call(document.querySelectorAll('#chs input[name=ct]'),function(c){T[c.value]=c.checked});
 STEPS.forEach(function(x){if(mode==='l'){if(x.lt)q.push(x.k)}else if(auto){if(x.ty!=='x'||x.k==='x0')q.push(x.k)}else if(T[x.ty]&&(x.g==='z'||M[x.g]))q.push(x.k)});return q}
function byK(k){for(var i=0;i<STEPS.length;i++)if(STEPS[i].k===k)return STEPS[i]}
function show(){var n=G.q.length;document.getElementById('gpi').style.width=(100*G.i/n)+'%%';
 if(G.i>=n){fr.style.display='none';document.getElementById('gbar').style.display='none';var e=document.getElementById('gend');e.style.display='block';
  e.innerHTML='<h2>🎉 أنهيت خطتك!</h2><p>فهمت: <b>'+G.ok+'</b> · أعدت: <b>'+G.re+'</b> · مررت دون فهم: <b>'+G.nx+'</b></p><p>عُد إلى الخطوات التي مررت بها دون فهم، ثم حلّ نموذج اختبار في ساعتين.</p><button class="go" id="gclose">العودة إلى المسار</button>';
  document.getElementById('gtt').textContent='النهاية';document.getElementById('gclose').onclick=close;return}
 var x=byK(G.q[G.i]);document.getElementById('gtt').textContent=(G.i+1)+'/'+n+' · '+x.l+': '+x.t;document.getElementById('ghint').textContent={f:'📖 اقرأ الدرس وحاول قبل أن ترى الحل، ثم اضغط «فهمت».',i:'✏️ حلّ التمارين واضغط «تحقق» بعد كل جواب.',a:'🎮 العب وحاول الحصول على أعلى نتيجة.',s:'📚 حلّ تمارين السلسلة على كراسك ثم تحقق.',w:'🧩 اقرأ الوضعية جيدًا، وابحث عن الأسئلة المخفية.',r:'📝 حلّ الفرض كأنك في القسم، ثم تحقق.',x:'🏁 حلّ النموذج في ساعتين دون حاسبة، ثم صحّحه.'}[x.ty]||'';document.getElementById('gopen').href=x.u;
 fr.style.display='block';document.getElementById('gbar').style.display='grid';document.getElementById('gend').style.display='none';
 if(fr.getAttribute('src')!==x.u)fr.setAttribute('src',x.u);sv()}
function open_(fresh){if(fresh||!G||G.i>=G.q.length){var q=pick();if(!q.length){alert0();return}G={q:q,i:0,ok:0,re:0,nx:0,sk:{}}}gv.style.display='flex';document.body.style.overflow='hidden';show()}
function alert0(){document.getElementById('gmsg').textContent='اختر مقطعًا ونوع عمل واحدًا على الأقل.'}
function close(){gv.style.display='none';document.body.style.overflow='';fr.removeAttribute('src');sv();location.reload()}
var FRESH=false;[].forEach.call(document.querySelectorAll('input[name=gm],#chs input'),function(c){c.addEventListener('change',function(){FRESH=true;bs.textContent='▶️ ابدأ الخطة الجديدة'})});
bs.onclick=function(){open_(FRESH);FRESH=false};document.getElementById('gr').onclick=function(){open_(true)};
document.getElementById('gx').onclick=close;
document.getElementById('g1').onclick=function(){var k=G.q[G.i];s[k]=1;try{localStorage.setItem(K,JSON.stringify(s))}catch(e){}G.ok++;G.i++;show()};
document.getElementById('g2').onclick=function(){G.re++;fr.removeAttribute('src');setTimeout(function(){fr.setAttribute('src',byK(G.q[G.i]).u)},30)};
document.getElementById('g3').onclick=function(){G.nx++;G.i++;show()};
document.getElementById('g4').onclick=function(){var k=G.q[G.i];if(!G.sk[k]){G.sk[k]=1;G.q.splice(G.i,1);G.q.push(k)}else{G.i++}show()};
[].forEach.call(document.querySelectorAll('input[name=gm]'),function(r){r.onchange=function(){document.getElementById('chs').hidden=document.querySelector('input[name=gm]:checked').value!=='c'}});
})();'''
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
    def first(d, pats):
        fs = sorted(f for f in os.listdir(f'{L}/t1/{d}') if f.endswith('.html')) if os.path.isdir(f'{L}/t1/{d}') else []
        for pt in pats:
            for f in fs:
                if re.fullmatch(pt, f): return (f'{d}/{f}', title(f'{L}/t1/{d}/{f}'))
    TY = {'f': 'افهم', 'i': 'أُتقن', 'a': 'لعبة', 's': 'سلسلة', 'w': 'وضعية', 'r': 'فرض', 'x': 'اختبار'}
    steps = []
    def add(k, ut, ty, g, lite=0):
        if ut: steps.append(dict(k=k, u=ut[0], t=ut[1], l=TY[ty], ty=ty, g=g, lt=lite))
    for m in ms:
        for j, ut in enumerate(fh.get(m, [])): add(f'f{m}{j}', ut, 'f', m)
        for j, ut in enumerate(it.get(m, [])): add(f'i{m}{j}', ut, 'i', m)
        add(f'a{m}', first('al3ab', [rf'al3ab-m{m}\.html']), 'a', m, 1)
        add(f's{m}', first('series', [rf'serie-m{m}-saghira-1\.html', rf'serie-m{m}-1\.html', rf'serie-m{m}-.*\.html']), 's', m, 1)
        add(f'w{m}', first('idmaj', [rf'idmaj-m{m}\.html', rf'idmaj-kulli-m{m}-1\.html', rf'idmaj-.*-m{m}.*\.html']), 'w', m)
    frd = sorted(f for f in os.listdir(f'{L}/t1/fard') if re.fullmatch(r'fard-\d+\.html', f)) if os.path.isdir(f'{L}/t1/fard') else []
    if frd: add('r0', (f'fard/{frd[-1]}', title(f'{L}/t1/fard/{frd[-1]}')), 'r', 'z', 1)
    add('w0', first('idmaj', [r'idmaj-m12\.html', r'idmaj-ikhtibar-1\.html']), 'w', 'z', 1)
    for j, f in enumerate(ex): add(f'x{j}', (f'ikhtibar/{f}', f'نموذج الاختبار {j+1}'), 'x', 'z', 1 if j == 0 else 0)
    chs = ('<div style="font-weight:700">المقاطع:</div>' + ''.join(f'<label><input type="checkbox" name="cm" value="{m}" checked> المقطع {m}</label>' for m in ms) +
        '<div style="font-weight:700;margin-top:6px">أنواع العمل:</div>' + ''.join(f'<label><input type="checkbox" name="ct" value="{k}"{" checked" if k != "x" else ""}> {v}</label>' for k, v in [('f', '📖 افهم دروسي'), ('i', '✏️ أُتقن'), ('a', '🎮 ألعاب'), ('s', '📚 سلاسل'), ('r', '📝 فرض'), ('w', '🧩 وضعيات'), ('x', '🏁 نماذج الاختبار')]))
    nlite = sum(1 for x in steps if x['lt'])
    nauto = sum(1 for x in steps if x['ty'] != 'x' or x['k'] == 'x0')
    guided = ('<section class="card day" style="border:3px solid #d97706"><h2>🚀 المراجعة الموجَّهة: اضغط «ابدأ» ونحن نرتّب لك العمل</h2>'
      '<ol style="margin:4px 0 8px;padding-right:22px"><li>اختر الخطة.</li><li>اضغط <b>▶️ ابدأ</b>: تظهر لك خطوة واحدة في كل مرة (درس، تمارين، لعبة، سلسلة، فرض، وضعية، اختبار).</li>'
      '<li>اقرأ وحلّ، واضغط «تحقق» داخل الصفحة.</li><li>ثم اختر من الأزرار أسفل الشاشة:</li></ol>'
      '<div style="display:grid;grid-template-columns:1fr 1fr;gap:6px;margin:0 0 8px;font-size:.88rem">'
      '<div style="background:#dcfce7;border-radius:8px;padding:5px 8px"><b>✅ فهمت</b>: أنهيتها، انتقل</div><div style="background:#f1f5f9;border-radius:8px;padding:5px 8px"><b>🔁 أعد</b>: أريد إعادتها</div>'
      '<div style="background:#dbeafe;border-radius:8px;padding:5px 8px"><b>⬅️ الموالي</b>: انتقل دون تسجيل</div><div style="background:#fef3c7;border-radius:8px;padding:5px 8px"><b>⏭️ تخطي</b>: أؤجلها لآخر الخطة</div></div>'
      f'<label class="opt"><input type="radio" name="gm" value="l" checked>⭐ خطة خفيفة ({nlite} خطوات، موصى بها): لكل مقطع لعبة وسلسلة صغيرة، ثم وضعية وفرض ونموذج اختبار</label>'
      f'<label class="opt"><input type="radio" name="gm" value="a">💪 خطة كاملة ({nauto} خطوة، لمن يريد المزيد): كل مقطع: افهم ← أُتقن ← لعبة ← سلسلة ← وضعية، ثم فرض ووضعية ونموذج اختبار</label>'
      '<label class="opt"><input type="radio" name="gm" value="c">أختار بنفسي المقاطع وأنواع العمل</label>'
      f'<div id="chs" hidden>{chs}</div>'
      '<p style="margin:8px 0 0;text-align:center"><button class="go" id="gs" style="font-size:1.2rem;padding:12px 30px">▶️ ابدأ</button> <button class="go" id="gr" hidden style="background:#64748b;font-size:.9rem">خطة جديدة</button></p><p class="note" id="gmsg"></p></section>')
    body.append(guided)
    body.append(f'<script>var STEPS={json.dumps(steps, ensure_ascii=False)};</script>')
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
<main>{''.join(body)}</main><div id="gv"><div class="gt"><b id="gtt"></b><a id="gopen" target="_blank" rel="noopener">↗</a><button id="gx">✕ خروج</button></div><div class="gp"><i id="gpi"></i></div><div id="ghint" style="background:#fffbeb;color:#92400e;font-size:.85rem;font-weight:700;padding:4px 10px"></div><iframe id="gf" title="خطوة المراجعة"></iframe><div id="gend"></div><div class="gb" id="gbar"><button class="b1" id="g1">✅ فهمت</button><button class="b2" id="g2">🔁 أعد</button><button class="b3" id="g3">⬅️ الموالي</button><button class="b4" id="g4">⏭️ تخطي</button></div></div><script>{JS % {'L': L}}</script></body></html>'''
    open(f'{L}/t1/muraja3a.html', 'w', encoding='utf-8').write(page)
for L in LV: build(L)
