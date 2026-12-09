/* عدّاد زيارات منصة الرياضيات — الأستاذ يوسفي السوفي
   يُلصق في: Google Sheets ← الإضافات (Extensions) ← Apps Script، ثم «نشر» كتطبيق ويب (Web app).
   ما يُحفظ: تاريخ الزيارة + عنوان الصفحة + رقم عشوائي مجهول يولّده الجهاز نفسه (لعدّ الأجهزة المختلفة).
   لا اسم، لا عنوان IP، لا بريد. الرقم لا يدلّ على صاحب الجهاز.
   بعد اللصق: «نشر» ← «إدارة عمليات النشر» ← ✏️ ← الإصدار: «إصدار جديد» ← نشر (حتى يبقى نفس الرابط).
   الجدول يبقى في حساب الأستاذ على جوجل، ولا يراه غيره. */
var SHEET_NAME = "زيارات";
var TZ = "Africa/Algiers";

function doGet(e) {
  var p = (e && e.parameter) || {};
  if (p.a === "hit") return json_(hit_(p.p, p.u));
  if (p.a === "c") return json_(c_(p));
  if (p.a === "q") return json_(q_(p));
  if (p.a === "on") return json_(online_(p.p, p.u));
  if (p.a === "t") return json_(time_(p.p, p.u, p.s));
  if (p.a === "cfg") return json_(cfg_());
  if (p.a === "setfard") return json_(setfard_(p));
  if (p.a === "stats") { var st = stats_(); st.online = onlineNow_(); return json_(st); }
  return json_({ ok: true });
}

/* 2026-12-02 «خانة الفرض» on the home page, switched on/off by the teacher from his phone (👁️ card).
   Kept in Script Properties (not in the sheet). The FIRST code he types becomes the teacher code (only its hash is kept);
   later changes need the same code, so pupils cannot change it. fard = {"4m": "2026-12-20", …} (date of the فرض) */
function cfg_() {
  var c = CacheService.getScriptCache(), v = c.get("cfg");
  if (!v) { v = PropertiesService.getScriptProperties().getProperty("fard") || "{}"; c.put("cfg", v, 300); }
  return { ok: true, fard: JSON.parse(v) };
}
function setfard_(p) {
  var pin = String(p.k || ""), lv = String(p.l || ""), d = String(p.d || "");
  if (pin.length < 4 || !/^[1-4]m$/.test(lv) || (d && !/^\d{4}-\d{2}-\d{2}$/.test(d))) return { ok: false, err: "bad" };
  var h = Utilities.base64Encode(Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, pin + "|math-prof"));
  var pr = PropertiesService.getScriptProperties(), lock = LockService.getScriptLock();
  if (!lock.tryLock(8000)) return { ok: false, err: "busy" };
  try {
    var old = pr.getProperty("pin");
    if (!old) pr.setProperty("pin", h); else if (old !== h) return { ok: false, err: "pin" };
    var f = JSON.parse(pr.getProperty("fard") || "{}"), g = {};
    Object.keys(f).forEach(function (k) { if (k !== lv) g[k] = f[k]; });
    if (d) g[lv] = d;
    pr.setProperty("fard", JSON.stringify(g));
    CacheService.getScriptCache().remove("cfg");
    return { ok: true, fard: g };
  } finally { lock.releaseLock(); }
}

function sheet_() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sh = ss.getSheetByName(SHEET_NAME);
  if (!sh) { sh = ss.insertSheet(SHEET_NAME); sh.appendRow(["التاريخ", "الصفحة", "الجهاز"]); }
  return sh;
}

/* one visit: only addresses of the site's own pages are accepted */
function hit_(page, uid) {
  page = String(page || "/").slice(0, 150);
  if (!/^[A-Za-z0-9_\-\/\.]+$/.test(page)) return { ok: false };
  uid = /^[a-z0-9]{12}$/.test(String(uid || "")) ? String(uid) : "";
  var lock = LockService.getScriptLock();
  if (!lock.tryLock(8000)) return { ok: false };
  try { sheet_().appendRow([new Date(), page, uid]); } finally { lock.releaseLock(); }
  if (uid) online_(page, uid);
  return { ok: true };
}

/* 🎓 a certificate saved or shared by a pupil → sheet «الشهادات» */
function c_(p) {
  var page = String(p.p || "").slice(0, 150), uid = String(p.u || ""), k = String(p.k || "").replace(/[<>=]/g, "").slice(0, 120);
  if (!/^[A-Za-z0-9_\-\/\.]*$/.test(page) || !/^[a-z0-9]{12}$/.test(uid) || !k) return { ok: false };
  var ss = SpreadsheetApp.getActiveSpreadsheet(), sh = ss.getSheetByName("الشهادات"), lock = LockService.getScriptLock();
  if (!lock.tryLock(8000)) return { ok: false };
  try {
    if (!sh) { sh = ss.insertSheet("الشهادات"); sh.appendRow(["التاريخ", "الصفحة", "الجهاز", "الشهادة"]); }
    sh.appendRow([new Date(), page || "/", uid, k]);
  } finally { lock.releaseLock(); }
  return { ok: true };
}

function certs_(now) {
  var sh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName("الشهادات");
  if (!sh) return null;
  var res = { n: 0, dev: 0, types: {} }, dv = {}, once = {};
  sh.getDataRange().getValues().slice(1).forEach(function (r) {
    var d = new Date(r[0]); if (now - d > 7 * 864e5) return;
    /* the same certificate saved again (repeated taps) by the same device the same day counts once */
    var key = r[2] + "|" + r[3] + "|" + Utilities.formatDate(d, TZ, "yyyy-MM-dd");
    if (once[key]) return; once[key] = 1;
    res.n++; dv[r[2]] = 1;
    var t = String(r[3]).split(" — ")[0]; res.types[t] = (res.types[t] || 0) + 1;
  });
  res.dev = Object.keys(dv).length;
  return res;
}

/* marks obtained (7 days): the last row of each (device, page, day) with a mark out of n and ≥1 check, brought to /20 */
function marks_(now) {
  var sh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName("الأسئلة");
  if (!sh) return null;
  var last = {};
  sh.getDataRange().getValues().slice(1).forEach(function (r) {
    var d = new Date(r[0]); if (now - d > 7 * 864e5) return;
    last[r[2] + "|" + r[1] + "|" + Utilities.formatDate(d, TZ, "yyyy-MM-dd")] = r;
  });
  /* the mark counts only when the activity was FINISHED (🏁): a mark read when the pupil left after one question
     is not his mark. «quit1» = share of started activities left after ONE check. */
  var res = { n: 0, avg: 0, lt5: 0, b5: 0, b10: 0, ge15: 0, started: 0, quit1: 0 }, sum = 0, q1 = 0;
  Object.keys(last).forEach(function (k) {
    var r = last[k], c = Number(r[3]) || 0;
    if (!c) return;
    res.started++; if (c === 1 && Number(r[8]) !== 1) q1++;
  });
  res.quit1 = res.started ? Math.round(100 * q1 / res.started) : 0;
  Object.keys(last).forEach(function (k) {
    var r = last[k], m = Number(r[5]), n = Number(r[6]), c = Number(r[3]) || 0;
    if (!(n > 0) || m < 0 || !c || Number(r[8]) !== 1) return;
    var v = Math.min(20, 20 * m / n); res.n++; sum += v;
    if (v < 5) res.lt5++; else if (v < 10) res.b5++; else if (v < 15) res.b10++; else res.ge15++;
  });
  res.avg = res.n ? Math.round(sum / res.n * 10) / 10 : 0;
  /* 📈 engagement: share of started activities finished (🏁), activities per pupil-day */
  var st = 0, fin = 0, dd = {};
  Object.keys(last).forEach(function (k) {
    var r = last[k]; if (!(Number(r[3]) > 0)) return;
    st++; if (Number(r[8]) === 1) fin++;
    var p = k.split("|"); dd[p[0] + "|" + p[2]] = 1;
  });
  var nd = Object.keys(dd).length;
  res.eng = st ? { done: Math.round(100 * fin / st), perDay: Math.round(st / nd * 10) / 10 } : null;
  return res;
}

/* 🔎 one visit of an activity page: checks, right answers, mark / max, active seconds → sheet «الأسئلة» */
function q_(p) {
  var page = String(p.p || "").slice(0, 150), uid = String(p.u || "");
  if (!/^[A-Za-z0-9_\-\/\.]+$/.test(page) || !/^[a-z0-9]{12}$/.test(uid)) return { ok: false };
  var num = function (v, lo, hi) { v = Number(v); return isFinite(v) && v >= lo && v <= hi ? Math.round(v * 100) / 100 : -1; };
  var row = [new Date(), page, uid, num(p.c, 0, 500), num(p.r, -1, 500), num(p.m, -1, 1000), num(p.n, -1, 1000), num(p.s, 0, 7200), p.f === "1" ? 1 : 0];
  var ss = SpreadsheetApp.getActiveSpreadsheet(), sh = ss.getSheetByName("الأسئلة"), lock = LockService.getScriptLock();
  if (!lock.tryLock(8000)) return { ok: false };
  try {
    if (!sh) { sh = ss.insertSheet("الأسئلة"); sh.appendRow(["التاريخ", "الصفحة", "الجهاز", "مرات التحقق", "إجابات صحيحة", "العلامة", "من", "الثواني", "أنهى"]); }
    sh.appendRow(row);
  } finally { lock.releaseLock(); }
  return { ok: true };
}

/* diagnosis per page over 7 days: the LAST row of each (device, page, day) is one visit.
   u = unclear (≥60% of visits left before any check), h = hard (<35% of checks right), g = good */
function diag_(now) {
  var sh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName("الأسئلة");
  if (!sh) return [];
  var last = {};
  sh.getDataRange().getValues().slice(1).forEach(function (r) {
    var d = new Date(r[0]); if (now - d > 7 * 864e5) return;
    last[r[2] + "|" + r[1] + "|" + Utilities.formatDate(d, TZ, "yyyy-MM-dd")] = r;
  });
  var pg = {};
  Object.keys(last).forEach(function (k) {
    var r = last[k], o = pg[r[1]] || (pg[r[1]] = { n: 0, no: 0, c: 0, ok: 0, s: 0 });
    o.n++; o.s += Number(r[7]) || 0;
    var c = Number(r[3]) || 0, ok = Number(r[4]);
    if (!c) o.no++;
    else if (ok >= 0) { o.c += c; o.ok += Math.min(ok, c); }
  });
  var out = [];
  Object.keys(pg).forEach(function (p) {
    var o = pg[p]; if (o.n < 3) return;
    var no = Math.round(100 * o.no / o.n), ok = o.c ? Math.round(100 * o.ok / o.c) : 0;
    var k = no >= 60 ? "u" : !o.c ? "x" : ok < 35 ? "h" : "g";   /* x = answers not measurable (no «7 / 20» mark on the page) */
    out.push({ p: p, n: o.n, no: no, ok: ok, min: Math.round(o.s / 60 / o.n * 10) / 10, k: k });
  });
  var rank = { u: 0, h: 1, g: 2, x: 3 };
  out.sort(function (a, b) { return rank[a.k] - rank[b.k] || b.n - a.n; });
  return out.slice(0, 10);
}

/* «online now»: device → [time, level] kept 10 minutes in the script's memory (CacheService), NOT written in the sheet */
function online_(page, uid) {
  if (!/^[a-z0-9]{12}$/.test(String(uid || ""))) return { ok: false };
  var m = /^([1-4]m)\//.exec(String(page || "")), lock = LockService.getScriptLock();
  if (!lock.tryLock(5000)) return { ok: false };
  try {
    var cache = CacheService.getScriptCache(), o = JSON.parse(cache.get("online") || "{}"), now = Date.now();
    var old = o[uid];
    o[uid] = [now, m ? m[1] : (old ? old[1] : "")];
    Object.keys(o).forEach(function (k) { if (now - o[k][0] > 5 * 6e4) delete o[k]; });
    cache.put("online", JSON.stringify(o), 600);
  } finally { lock.releaseLock(); }
  return { ok: true };
}

function onlineNow_() {
  var o = JSON.parse(CacheService.getScriptCache().get("online") || "{}"), now = Date.now();
  var res = { now: 0, levels: { "1m": 0, "2m": 0, "3m": 0, "4m": 0 } };
  Object.keys(o).forEach(function (k) {
    if (now - o[k][0] > 5 * 6e4) return;
    res.now++; if (res.levels[o[k][1]] != null) res.levels[o[k][1]]++;
  });
  return res;
}

/* time really spent on a page (seconds, active and visible only), in its own sheet «المدة» */
function time_(page, uid, secs) {
  page = String(page || "/").slice(0, 150);
  secs = Math.round(Number(secs));
  if (!/^[A-Za-z0-9_\-\/\.]+$/.test(page) || !/^[a-z0-9]{12}$/.test(String(uid || "")) || !(secs >= 15 && secs <= 3600)) return { ok: false };
  var ss = SpreadsheetApp.getActiveSpreadsheet(), sh = ss.getSheetByName("المدة");
  var lock = LockService.getScriptLock();
  if (!lock.tryLock(8000)) return { ok: false };
  try {
    if (!sh) { sh = ss.insertSheet("المدة"); sh.appendRow(["التاريخ", "الصفحة", "الجهاز", "الثواني"]); }
    sh.appendRow([new Date(), page, String(uid), secs]);
  } finally { lock.releaseLock(); }
  return { ok: true };
}

/* numbers for the teacher's card (kept 2 minutes so the sheet is not read on every request) */
function stats_() {
  var cache = CacheService.getScriptCache(), c = cache.get("stats2");
  if (c) return JSON.parse(c);
  var rows = sheet_().getDataRange().getValues().slice(1);
  var now = new Date(), today = Utilities.formatDate(now, TZ, "yyyy-MM-dd");
  var res = { total: rows.length, today: 0, week: 0, pages: {} };
  /* real users = different devices (column 3); rows before this column existed have no device and are only page opens */
  var dev = {}, uT = {}, uW = {}, uM = {}, lv = { "1m": {}, "2m": {}, "3m": {}, "4m": {} }, since = null;
  rows.forEach(function (r) {
    var d = new Date(r[0]), o = res.pages[r[1]] || (res.pages[r[1]] = [0, 0]), age = now - d;
    var day = Utilities.formatDate(d, TZ, "yyyy-MM-dd"), u = String(r[2] || "");
    o[0]++;
    if (age <= 7 * 864e5) { res.week++; o[1]++; }
    if (day === today) res.today++;
    if (!u) return;
    if (!since || d < since) since = d;
    (dev[u] || (dev[u] = {}))[day] = 1;
    if (day === today) uT[u] = 1;
    if (age <= 7 * 864e5) { uW[u] = 1; var m = /^([1-4]m)\//.exec(String(r[1])); if (m) lv[m[1]][u] = 1; }
    if (age <= 30 * 864e5) uM[u] = 1;
  });
  var n = function (o) { return Object.keys(o).length; }, ids = Object.keys(dev);
  res.users = {
    today: n(uT), week: n(uW), month: n(uM), total: ids.length,
    returning: ids.filter(function (k) { return n(dev[k]) >= 2; }).length,
    levels: { "1m": n(lv["1m"]), "2m": n(lv["2m"]), "3m": n(lv["3m"]), "4m": n(lv["4m"]) },
    since: since ? Utilities.formatDate(since, TZ, "yyyy-MM-dd") : ""
  };
  /* time: total minutes over 7 days, and average per (device, day) that has some time */
  var tsh = SpreadsheetApp.getActiveSpreadsheet().getSheetByName("المدة");
  if (tsh) {
    var tot = 0, ud = {}, udAll = {};
    tsh.getDataRange().getValues().slice(1).forEach(function (r) {
      var d = new Date(r[0]); if (isNaN(d)) return;
      var sec = Number(r[3]) || 0, k = r[2] + "|" + Utilities.formatDate(d, TZ, "yyyy-MM-dd");
      udAll[k] = (udAll[k] || 0) + sec;                                  /* all time (since the time sheet began) */
      if (now - d <= 7 * 864e5) { tot += sec; ud[k] = (ud[k] || 0) + sec; }
    });
    var nd = Object.keys(ud).length;
    res.users.minutes = Math.round(tot / 60);
    res.users.perUserDay = nd ? Math.round(tot / 60 / nd) : 0;
    /* stay = the TOTAL active time of one device inside a window (today / last 7 days / all time since the time sheet began).
       For each window: how many different devices reached 10 minutes, how many reached 20, the longest total stay (minutes),
       and the total active minutes of everybody. */
    var stay = function (map, onlyToday) {
      var by = {}, sum = 0, mx = 0, n10 = 0, n20 = 0;
      Object.keys(map).forEach(function (k) {
        var p = k.split("|");
        if (onlyToday && p[1] !== today) return;
        by[p[0]] = (by[p[0]] || 0) + map[k]; sum += map[k];
      });
      Object.keys(by).forEach(function (u) { if (by[u] > mx) mx = by[u]; if (by[u] >= 600) n10++; if (by[u] >= 1200) n20++; });
      return { n10: n10, n20: n20, max: Math.round(mx / 60), total: Math.round(sum / 60) };
    };
    res.users.stay = { today: stay(ud, true), week: stay(ud, false), all: stay(udAll, false) };
    /* kept for the older card: devices with 10+ minutes inside ONE day */
    var long7 = {}, longT = 0;
    Object.keys(ud).forEach(function (k) {
      if (ud[k] < 600) return;
      long7[k.split("|")[0]] = 1;
      if (k.split("|")[1] === today) longT++;
    });
    res.users.over10 = Object.keys(long7).length; res.users.over10Today = longT;
  }
  res.marks = marks_(now);
  if (res.marks && res.marks.eng) {
    res.eng = res.marks.eng;
    /* active days per pupil over the last 7 days (from the visits with a device) */
    var dw = {}; ids.forEach(function (k) { Object.keys(dev[k]).forEach(function (day) { if (now - new Date(day + "T12:00:00") <= 7 * 864e5) dw[k] = (dw[k] || 0) + 1; }); });
    var dk = Object.keys(dw); res.eng.days = dk.length ? Math.round(dk.reduce(function (a, k) { return a + dw[k]; }, 0) / dk.length * 10) / 10 : 0;
  }
  res.certs = certs_(now);
  res.diag = diag_(now);
  cache.put("stats2", JSON.stringify(res), 120);
  return res;
}

function json_(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}
