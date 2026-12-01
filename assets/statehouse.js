/* Statehouse, the governing simulator (statehouse/index.html).
   Content and state data: assets/statehouse-data.js (window.SH), built by _build/statehousedata.py.
   Nothing here is random: the same state, party and choices always give the same result. */
(function () {
  "use strict";
  var W = typeof window !== "undefined" ? window : this;
  var D = W.SH;
  if (!D) return;
  var KEY = "statehouse-v1";
  var SEAS = ["Winter", "Spring", "Summer", "Fall"];
  var PARTY = {R: "Republican", D: "Democrat", L: "Libertarian", I: "Independent"};
  var LEG = {R: "Republicans", D: "Democrats"};
  var BM = {};
  D.blocs.forEach(function (b) { BM[b.id] = b; });
  var FXL = {un: "Unemployment", inc: "Household income", cost: "Cost of living", tax: "Tax burden", serv: "Public services",
    safe: "Crime", free: "Liberty score", rb: "Yearly budget", fund: "Rainy-day fund"};
  var BETTER = {un: -1, inc: 1, cost: -1, tax: -1, serv: 1, safe: -1, free: 1, rb: 1, fund: 1, moved: 1};
  var STEP = ["Not started", "Mapped", "Passed", "Built and working"];
  /* tuning, checked by a headless run over all 50 states and 4 parties */
  var T = {base: 50, fat: 0.8, show: 3, trCap: 12, trGrow: 1.05, ad: 4, adKeep: 0.4, leg: 4, relCap: 20, relGrow: 1.03, resHelp: 4, resOther: 1,
    sunsetV: 6, sunsetLen: 8, orderM: 0.6, ballotB: 0.7, referNeed: 60, ballotRel: -2, openRes: 2};
  /* the routes a proposal can take */
  var PATHS = {
    bill: ["Pass it as a bill", "A normal vote in the legislature."],
    sunset: ["Bill with a sunset clause", "Fence-sitters accept a trial run: +" + T.sunsetV + " votes. It ends after " + T.sunsetLen + " seasons unless you pass it again."],
    order: ["Executive order", "No vote. It does about " + Math.round(T.orderM * 100) + "% as much as a law, and a judge or the next governor can undo it."],
    ballot: ["Take it to the voters", "Gather signatures and skip the legislature. Voters decide next season, and lawmakers resent being gone around."],
    refer: ["Ask lawmakers to put it on the ballot", "A constitutional change: " + T.referNeed + " of 100 votes sends it to the voters next season."]
  };

  /* ------------------------------------------------------------ helpers */
  function clamp(x, a, b) { return x < a ? a : x > b ? b : x; }
  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return {"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c];
    });
  }
  function stop(s) { return /[.?!]$/.test(s) ? s : s + "."; }
  function sign(v, d) { var s = Math.abs(v).toFixed(d); return (v > 0 ? "+" : v < 0 ? "−" : "") + s; }
  function comma(n) { return Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ","); }
  function round2(n) { var a = Math.abs(n), q = a >= 10000 ? 1000 : a >= 1000 ? 100 : 10; return Math.round(n / q) * q; }
  function people(n) { // a group's size, in plain words
    if (n >= 1e6) return (n / 1e6).toFixed(n >= 1e7 ? 0 : 1).replace(/\.0$/, "") + " million";
    return comma(round2(n));
  }
  function votes(n) { var r = round2(n); return r === 0 ? "0" : (r > 0 ? "+" : "−") + comma(Math.abs(r)); }
  function money(m) {
    var a = Math.abs(m), neg = m < 0 ? "−" : "";
    if (a >= 1000) return neg + "$" + (a / 1000).toFixed(1).replace(/\.0$/, "") + " billion";
    return neg + "$" + comma(a) + " million";
  }
  function icon(n) { return '<svg class="sh-ic" viewBox="0 0 48 48" aria-hidden="true" focusable="false"><use href="../assets/icons.svg#' + n + '"></use></svg>'; }
  function st(g) { return D.states[g.st]; }
  function when(t) { return SEAS[t % 4] + " of Year " + (Math.floor(t / 4) + 1); }
  function tpl(g, s, t) {
    var S = st(g);
    return String(s || "").replace(/\{(\w+)\}/g, function (m, k) {
      if (k === "yr") return String(Math.floor((t == null ? g.t : t) / 4) + 1);
      var v = S.v[k];
      return v == null ? m : v;
    });
  }
  function cond(g, c) {
    if (!c) return true;
    var f = st(g).fl;
    return [].concat(c).every(function (k) { return k.charAt(0) === "!" ? !f[k.slice(1)] : !!f[k]; });
  }
  function scaled(g, fx, sc, m) {
    var S = st(g), out = {};
    for (var k in fx) { var v = fx[k] * (m == null ? 1 : m); if (sc && sc[k]) v *= S.f[sc[k]]; out[k] = v; }
    return out;
  }
  function addFx(g, d, s) { for (var k in d) g.ind[k] += d[k] * s; }
  function scaledB(g, b, bs, m) {
    var S = st(g), out = {};
    for (var k in b) { var v = b[k] * m; if (bs && bs[k]) v *= S.f[bs[k]]; out[k] = v; }
    return out;
  }
  function addB(g, b, s) { for (var k in b) g.bl[k].dir += b[k] * (s == null ? 1 : s); }
  function merge(a, b) { for (var k in b) a[k] = (a[k] || 0) + b[k]; return a; }

  /* ------------------------------------------------------------ the model */
  function startMood(S, b, party) {
    var lean = clamp(S.p24 / 20, -1.5, 1.5), aff = 0;
    if (party === "R") aff = 18 * b.lean + 8 * lean;
    else if (party === "D") aff = -18 * b.lean - 8 * lean;
    else if (party === "L") aff = b.id === "liberty" ? 15 : (b.id === "business" || b.id === "city") ? 3 : -3;
    else aff = b.id === "liberty" ? 6 : 0;
    return clamp(T.base + aff, 20, 80);
  }
  function concerns(g) {
    var i = g.ind, S = st(g);
    return {
      tax: -(i.tax - 100) * 0.8,
      jobs: -(i.un - S.un) * 8 + i.inc * 0.8,
      cost: -(i.cost - 100) * 0.8,
      serv: (i.serv - 100) * 0.6,
      safe: -(i.safe - 100) * 0.6,
      free: (i.free - S.free0) * 0.4,
      budget: Math.min(0, i.rb + 1) * 2 + (i.fund < 0 ? -8 : 0)
    };
  }
  function mood(g, id, c) {
    c = c || concerns(g);
    var b = BM[id], x = g.base[id], s = g.bl[id];
    for (var k in b.w) x += b.w[k] * c[k] * 0.5;
    return clamp(x + s.dir + s.tr + s.ad - (g.fat || 0), 0, 100);
  }
  function approval(g) {
    var c = concerns(g), S = st(g), a = 0;
    D.blocs.forEach(function (b) { a += S.sh[b.id] * mood(g, b.id, c); });
    return a;
  }
  function unrest(g) {
    var c = concerns(g), S = st(g), u = 0;
    D.blocs.forEach(function (b) { u += S.sh[b.id] * Math.max(0, 25 - mood(g, b.id, c)) / 25 * 100; });
    return u;
  }
  function legBase(g, maps) {
    var S = st(g), p = g.party, L = S.leg, base;
    if (p === "R" || p === "D") base = L === p ? 64 : L === "split" ? 46 : 30;
    else base = L === "split" ? 40 : 36;
    if (S.sup && S.sup !== p) base -= 6;
    // fair maps: closer seats, a legislature that looks more like the voters
    if (maps || (g.mech && g.mech.maps)) base = Math.round(base + (46 - base) * 0.5);
    return base;
  }
  function legNow(g) { return Math.round(legBase(g) + g.rel + (approval(g) - 50) * 0.3 - unrest(g) / 5); }
  function support(g, o) {
    var S = st(g), s = legNow(g);
    if (o.how === "budget") s += 18;
    else if (o.side === "both") s += 6;
    else if (o.side && S.leg !== "split") s += o.side === S.leg ? 10 : -10;
    return Math.round(s);
  }

  /* ------------------------------------------------------------ who it moves, in voters */
  function voters(g, id) { var S = st(g); return S.sh[id] * S.tv; }
  // How each group's mood would move if fx and b happened now, and what that is in voters.
  function impact(g, fx, b) {
    var c0 = concerns(g), keep = {}, k;
    for (k in fx) { keep[k] = g.ind[k]; g.ind[k] += fx[k]; }
    var c1 = concerns(g);
    for (k in keep) g.ind[k] = keep[k];
    var rows = [], net = 0, gain = 0, loss = 0;
    D.blocs.forEach(function (bl) {
      var id = bl.id, m0 = mood(g, id, c0), x = (b && b[id]) || 0;
      g.bl[id].dir += x; var m1 = mood(g, id, c1); g.bl[id].dir -= x;
      var d = m1 - m0, v = voters(g, id), n = v * d / 100;
      rows.push({id: id, v: v, d: d, n: n});
      net += n; if (n > 0) gain += n; else loss -= n;
    });
    return {rows: rows, net: net, gain: gain, loss: loss};
  }
  function ripSum(g, o) {
    var fx = {}, b = {};
    (o.rip || []).forEach(function (r) {
      if (!cond(g, r["if"])) return;
      merge(fx, scaled(g, r.fx || {}, r.sc)); merge(b, scaledB(g, r.b || {}, r.bs, 1));
    });
    return {fx: fx, b: b};
  }

  /* ------------------------------------------------------------ the agenda: one proposal a season */
  function agStatus(g, id) { return (g.ag && g.ag[id]) || ""; }
  function agOpen(g, id) { var s = agStatus(g, id); return s !== "law" && s !== "pend"; }
  function pathOk(g, a, p) {
    if (a.paths.indexOf(p) < 0) return false;
    if (p === "ballot") return !!st(g).fl.ini;
    return true;
  }
  function ballotCost(g) { return g.mech && g.mech.hardpet ? 2 : 1; }
  function ballotYes(g, a) {
    var fx = scaled(g, a.fx || {}, a.sc), b = scaledB(g, a.b || {}, a.bs, 1), im = impact(g, fx, b), S = st(g), c = concerns(g), y = 0;
    im.rows.forEach(function (r) { y += S.sh[r.id] * clamp(50 + 3.5 * r.d + (mood(g, r.id, c) - 50) * 0.25, 3, 97); });
    return Math.round(y);
  }
  function agVote(g, a, p) {
    if (p === "order") return null;
    if (p === "ballot") return ballotYes(g, a);
    var v = support(g, {how: "bill", side: a.side}) + (a.vadj || 0);
    return p === "sunset" ? v + T.sunsetV : v;
  }
  function agNeed(p) { return p === "refer" ? T.referNeed : 50; }
  function agMult(p) { return p === "order" ? [T.orderM, T.orderM] : p === "ballot" || p === "refer" ? [1, T.ballotB] : [1, 1]; }
  function mechOn(g, d, a) {
    var m = a.mech; if (!m) return;
    if (m === "regcut") Object.keys(g.proj).forEach(function (k) { if (g.proj[k].s === 0) g.proj[k].s = 1; });
    else if (m === "maps") g.q.push({at: g.t + 4, d: g.decs.indexOf(d), m: "maps"});
    else g.mech[m] = 1;
  }
  function mechOff(g, a) { if (a.mech && a.mech !== "regcut" && a.mech !== "maps") g.mech[a.mech] = 0; }
  function enact(g, d) {
    var a = D.agenda[d.a], mm = agMult(d.p), idx = g.decs.indexOf(d);
    var fx = scaled(g, a.fx || {}, a.sc, mm[0]), b = scaledB(g, a.b || {}, a.bs, mm[1]), im = impact(g, fx, b);
    d.net = im.net; d.gain = im.gain; d.loss = im.loss;
    d.fx = fx; addFx(g, fx, 1); d.b = b; addB(g, b);
    d.ok = true; d.pend = false; d.at = g.t; g.ag[d.a] = "law";
    (a.rip || []).forEach(function (r, ri) { if (cond(g, r["if"])) g.q.push({at: g.t + r.t, d: idx, ri: ri}); });
    if (d.p === "sunset") g.q.push({at: g.t + T.sunsetLen, d: idx, sun: 1});
    if (d.p === "order" && a.court) g.q.push({at: g.t + 2, d: idx, court: 1});
    if (d.p !== "ballot" && d.p !== "refer") {
      var worst = null, wv = -3.5;
      for (var k in b) if (b[k] < wv) { wv = b[k]; worst = k; }
      d.hurt = worst;
    }
    mechOn(g, d, a);
  }
  function propose(g, id, p) {
    var a = D.agenda[id];
    if (!a || g.days <= 0 || g.over || g.agT === g.t || !agOpen(g, id) || !pathOk(g, a, p)) return null;
    if (p === "ballot") { if (g.chest < ballotCost(g)) return null; g.chest -= ballotCost(g); g.rel = clamp(g.rel + T.ballotRel, -20, T.relCap); }
    var d = {a: id, p: p, t: g.t, ok: false, sup: null, fx: {}, b: {}, fired: {}, rfx: {}, rb: {}}, idx = g.decs.length, m, ok = true;
    var ti = tpl(g, a.ti);
    g.decs.push(d); g.agT = g.t; g.days -= 1; g.stats.agenda = (g.stats.agenda || 0) + 1;
    if (a.rel) g.rel = clamp(g.rel + a.rel, -20, T.relCap);
    if (p === "bill" || p === "sunset") {
      d.sup = agVote(g, a, p);
      if (d.sup >= 50) {
        enact(g, d);
        m = "“" + ti + "” passed with " + d.sup + " of 100 votes" + (p === "sunset" ? ", with a sunset clause: it ends in " + T.sunsetLen + " seasons unless you pass it again." : ".");
      } else {
        ok = false; d.b = scaledB(g, a.b || {}, a.bs, 0.4); addB(g, d.b); g.ag[id] = "failed";
        m = "“" + ti + "” failed: " + d.sup + " of 100 votes, and it needed 50. The people against it noticed you tried.";
      }
    } else if (p === "order") {
      enact(g, d);
      m = "You signed an executive order: “" + ti + ".” No vote needed, but it does less than a law" + (a.court ? ", and a judge may block it." : ".");
    } else if (p === "refer") {
      d.sup = agVote(g, a, p);
      if (d.sup >= T.referNeed) { d.pend = true; g.ag[id] = "pend"; g.q.push({at: g.t + 1, d: idx, vote: 1}); m = "Lawmakers voted " + d.sup + " of 100 to put “" + ti + "” on the ballot. Voters decide next season."; }
      else { ok = false; g.ag[id] = "failed"; m = "“" + ti + "” stayed off the ballot: " + d.sup + " of 100 votes, and a constitutional change needs " + T.referNeed + "."; }
    } else {
      d.pend = true; g.ag[id] = "pend"; g.q.push({at: g.t + 1, d: idx, vote: 1});
      m = "Your volunteers gathered the signatures. “" + ti + "” is on next season's ballot; polls have it at " + ballotYes(g, a) + "% yes.";
    }
    g.agM = m; g.dayLog.push({a: "agenda", m: m, ok: ok});
    return {m: m, ok: ok, d: d};
  }
  function dItem(d) { return d.a ? D.agenda[d.a] : D.cards[d.c].o[d.o]; }
  function dName(g, d) { return (d.a ? tpl(g, D.agenda[d.a].ti) : tpl(g, D.cards[d.c].ti, d.t)).replace(/[.?!]$/, ""); }
  function dLabel(d) { return d.a ? PATHS[d.p][0] : D.cards[d.c].o[d.o].l; }

  function newGame(code, party) {
    var S = D.states[code];
    var g = {v: 1, st: code, party: party, t: 0, screen: "brief",
      ind: {un: S.un, inc: 0, cost: 100, tax: 100, serv: 100, safe: 100, free: S.free0, fund: S.fund, rb: 0, pop: S.pop, moved: 0},
      bl: {}, base: {}, rel: 0, chest: 1, days: D.days, card: null, dec: null, follow: [], di: 0, q: [], decs: [], proj: {},
      news: [], dayLog: [], stats: {show: 0, leg: 0, money: 0, ads: 0, speech: 0, fix: 0, results: 0, agenda: 0}, hist: [], prev: {},
      recallW: 0, recallAt: -1, unrestN: 0, over: null, scaledUp: false, ag: {}, agT: -1, mech: {}};
    D.blocs.forEach(function (b) { g.bl[b.id] = {dir: 0, tr: 0, ad: 0}; g.base[b.id] = startMood(S, b, party); });
    // You won the election, so you start near half the state. Groups keep their differences;
    // a governor whose party fits the state starts a little ahead, one who doesn't a little behind.
    var a0 = 0, fit = party === "R" ? S.p24 / 10 : party === "D" ? -S.p24 / 10 : 0;
    D.blocs.forEach(function (b) { a0 += S.sh[b.id] * g.base[b.id]; });
    var shift = 51 + clamp(fit, -4, 4) - a0;
    D.blocs.forEach(function (b) { g.base[b.id] = clamp(g.base[b.id] + shift, 15, 85); });
    Object.keys(D.projects).forEach(function (p) { g.proj[p] = {s: 0, lock: false, shown: false, at: -1, faded: false, fx: {}}; });
    draw(g);
    g.hist.push(approval(g));
    snapMoods(g);
    return g;
  }
  function snapMoods(g) { var c = concerns(g); D.blocs.forEach(function (b) { g.prev[b.id] = mood(g, b.id, c); }); g.prevAp = approval(g); }

  function draw(g) {
    var S = st(g), t = g.t, id;
    if (t % 4 === 0) id = (g.ind.rb < (g.mech && g.mech.rainy ? -2.5 : -1.5) || g.ind.fund < 0) ? "budget_bad" : "budget";
    else if (S.fixed[String(t)]) id = S.fixed[String(t)];
    else if (g.follow.length) id = g.follow.shift();
    else if (g.di < S.deck.length) id = S.deck[g.di++];
    else id = "quiet";
    g.card = id; g.dec = null; g.days = D.days; g.dayLog = [];
  }

  function choose(g, oi) {
    if (g.dec !== null || g.over) return null;
    var c = D.cards[g.card], o = c.o[oi];
    var d = {c: g.card, o: oi, t: g.t, ok: true, sup: null, fx: {}, b: {}, fired: {}, rfx: {}, rb: {}};
    if (o.how === "bill" || o.how === "budget") { d.sup = support(g, o); d.ok = d.sup >= 50; }
    var idx = g.decs.length;
    if (d.ok) {
      d.fx = scaled(g, o.fx || {}, o.sc); d.b = scaledB(g, o.b || {}, o.bs, 1);
      var im = impact(g, d.fx, d.b); d.net = im.net; d.gain = im.gain; d.loss = im.loss;
      addFx(g, d.fx, 1); addB(g, d.b);
      (o.rip || []).forEach(function (r, ri) { if (cond(g, r["if"])) g.q.push({at: g.t + r.t, d: idx, ri: ri}); });
      if (o.court) g.q.push({at: g.t + 2, d: idx, court: 1});
      if (o.adv) { var p = g.proj[o.adv]; if (p.s < 2) { p.s = 2; d.adv = o.adv; } }
      if (o.then) g.follow.push(o.then);
      if (o.how !== "none") {
        var worst = null, wv = -3.5;
        for (var k in d.b) if (d.b[k] < wv) { wv = d.b[k]; worst = k; }
        d.hurt = worst;
      }
    } else if (o.how === "budget") {
      d.shut = true;
      D.blocs.forEach(function (b) { g.bl[b.id].dir -= 3; d.b[b.id] = -3; });
    } else {
      d.b = scaledB(g, o.b || {}, o.bs, 0.4); addB(g, d.b);
    }
    g.decs.push(d); g.dec = idx;
    return d;
  }

  function projVote(g, extra) { return legNow(g) + 6 + (extra || 0); }
  function projStep(g, id) {
    var p = g.proj[id], P = D.projects[id], S = st(g);
    if (p.s === 0) { p.s = 1; return {ok: true, m: "You mapped every step of " + P.name.toLowerCase() + " in " + S.n + ": " + P.now + " Now you know exactly what to fix."}; }
    if (p.s === 1) {
      var v = projVote(g);
      if (v < 50) return {ok: false, m: "The " + P.name.toLowerCase() + " fix fell short in the legislature: " + v + " of 100 votes, and it needs 50. Work the legislature and try again."};
      p.s = 2; addB(g, P.pass_b || {});
      return {ok: true, m: "The " + P.name.toLowerCase() + " fix passed with " + v + " of 100 votes. Passing isn't fixing: now build it so it works."};
    }
    if (p.s === 2) {
      p.s = 3; p.at = g.t;
      var half = scaled(g, P.fx, P.sc, 0.5); addFx(g, half, 1); p.fx = merge({}, half);
      g.q.push({at: g.t + 2, p: id});
      var m = "It's built: " + P.fix + " The first results show up now, and more in two seasons.";
      if (!g.scaledUp) {
        g.scaledUp = true;
        Object.keys(g.proj).forEach(function (k) { if (g.proj[k].s === 0) g.proj[k].s = 1; });
        m += " Scale what works: your team knows how to map a system now, so every other fix starts already mapped.";
      }
      return {ok: true, m: m};
    }
    if (p.s === 3 && !p.lock && !p.faded) {
      var lv = projVote(g, 10);
      if (lv < 50) return {ok: false, m: "Locking in " + P.name.toLowerCase() + " fell short: " + lv + " of 100 votes, and it needs 50."};
      p.lock = true;
      return {ok: true, m: P.name + " is locked in: the old process is repealed, the new one is the default, and results are tracked in public. It can't quietly go back."};
    }
    return {ok: false, m: "Nothing left to do on " + P.name.toLowerCase() + "."};
  }
  function nextStep(g, id) {
    var p = g.proj[id];
    if (p.s === 0) return "Map every step";
    if (p.s === 1) return "Pass the fix (" + projVote(g) + " of 100 votes now, 50 passes)";
    if (p.s === 2) return "Build it so it works";
    if (p.s === 3 && !p.lock && !p.faded) return "Lock it in (" + projVote(g, 10) + " of 100 votes now, 50 passes)";
    return null;
  }

  function act(g, a, arg) {
    if (g.days <= 0 || g.over) return null;
    var m = "", ok = true;
    if (a === "show") {
      var s = g.bl[arg]; if (!s) return null;
      s.tr = Math.min(T.trCap, s.tr + T.show);
      m = "You showed up for " + BM[arg].name.toLowerCase() + ": town halls, a plant tour, a diner. Trust +" + T.show + ", and it grows every season you keep it.";
    } else if (a === "leg") { g.rel = Math.min(T.relCap, g.rel + T.leg); m = "You worked the legislature: breakfasts, district visits, favors. +" + T.leg + " votes on everything, and relationships grow.";
    } else if (a === "money") { g.chest += 1; m = "You raised money. Your war chest is " + g.chest + ".";
    } else if (a === "ads") {
      if (g.chest < 1) return null;
      g.chest -= 1; D.blocs.forEach(function (b) { g.bl[b.id].ad += T.ad; });
      m = "Your ads ran statewide. Everyone likes you a little more, for now. Money spikes, then it fades: most of it is gone by next season.";
    } else if (a === "speech") {
      g.bl.liberty.dir += 2;
      m = "Great speech about freedom. The liberty voters loved it. Nobody else's life changed, so nobody else noticed.";
    } else if (a === "fix") {
      var r = projStep(g, arg); if (!r) return null; m = r.m; ok = r.ok;
    } else if (a === "results") {
      var p = g.proj[arg], P = D.projects[arg];
      if (!p || p.s !== 3 || p.shown) return null;
      p.shown = true;
      var ob = g.mech && g.mech.open ? T.openRes : 0;
      D.blocs.forEach(function (b) { g.bl[b.id].tr = Math.min(T.trCap, g.bl[b.id].tr + (P.help.indexOf(b.id) >= 0 ? T.resHelp : T.resOther) + ob); });
      m = "You showed " + st(g).n + " what works now, not what you passed. " + P.name + ": how long? " + P.q4[0] + " How much? " + P.q4[1] +
        " What if I mess up? " + P.q4[2] + " Can I figure it out? " + P.q4[3] + (ob ? " Your open checkbook lets anyone check the numbers, so it lands harder." : "");
    } else return null;
    g.days -= 1; g.stats[a] = (g.stats[a] || 0) + 1;
    g.dayLog.push({a: a, m: m, ok: ok});
    return {m: m, ok: ok};
  }

  function fire(g, it) {
    if (it.p) {
      var p = g.proj[it.p], P = D.projects[it.p];
      if (p.faded) return;
      var half = scaled(g, P.fx, P.sc, 0.5); addFx(g, half, 1); merge(p.fx, half);
      g.news.push({k: "good", h: P.name + ": the results are showing up", x: "Time compounds. A fix that works keeps paying, season after season.", fx: half});
      return;
    }
    var d = g.decs[it.d];
    if (it.vote) {
      var a = D.agenda[d.a], yes = ballotYes(g, a), ti = tpl(g, a.ti);
      d.yes = yes; d.pend = false;
      if (yes >= 50) {
        enact(g, d);
        g.news.push({k: "good", h: "Voters pass “" + ti + ",” " + yes + "% to " + (100 - yes) + "%", x: "It's law, and because voters passed it, it can't be repealed by petition."});
      } else {
        g.ag[d.a] = "failed";
        g.news.push({k: "bad", h: "Voters reject “" + ti + ",” " + (100 - yes) + "% to " + yes + "%", x: "Nothing changes. You can try again another season."});
      }
      return;
    }
    if (!d || !d.ok || d.rep || d.blocked || d.exp) return;
    var o = dItem(d), nm = dName(g, d);
    if (it.m === "maps") {
      g.mech.maps = 1;
      g.news.push({k: "good", h: "The new maps are in", x: "Fewer safe seats and closer races: the legislature looks more like the state. A typical bill now starts at " + legNow(g) + " of 100 votes."});
      return;
    }
    if (it.sun) {
      addFx(g, d.fx, -1); addB(g, d.b, -0.5); d.exp = true; g.ag[d.a] = "expired"; mechOff(g, o);
      g.news.push({k: "warn", h: "“" + nm + "” expired under its sunset clause", x: "What it did is undone. Pass it again from your agenda if you want it back."});
      return;
    }
    if (it.court) {
      addFx(g, d.fx, -1); d.blocked = true; if (d.a) { g.ag[d.a] = "blocked"; mechOff(g, o); }
      g.news.push({k: "bad", h: "A judge blocks your order on " + nm.toLowerCase(), x: "An executive order that reaches past your authority ends up in court. The order is off."});
      return;
    }
    var r = o.rip[it.ri];
    var fx = scaled(g, r.fx || {}, r.sc), b = scaledB(g, r.b || {}, r.bs, 1);
    addFx(g, fx, 1); addB(g, b); merge(d.rfx, fx); merge(d.rb, b);
    d.fired[it.ri] = g.t;
    if (r.card) g.follow.push(r.card);
    g.news.push({k: "rip", o: r.o, h: tpl(g, r.h), x: tpl(g, r.x), from: nm + ": " + dLabel(d), at: when(d.t), fx: fx, b: b, src: r.src});
  }

  function endSeason(g) {
    if (g.dec === null || g.over) return;
    var S = st(g), i = g.ind;
    g.news = [];
    D.blocs.forEach(function (b) { var s = g.bl[b.id]; s.tr = Math.min(T.trCap, s.tr * T.trGrow); s.ad *= T.adKeep; s.dir *= 0.92; });
    g.rel = clamp(g.rel * T.relGrow, -20, T.relCap);
    g.fat = (g.fat || 0) + T.fat;
    // people vote with their feet
    var att = clamp(-(i.un - S.un) * 1.5 - (i.cost - 100) * 0.08 - (i.tax - 100) * 0.06 + (i.serv - 100) * 0.03 +
      (i.free - S.free0) * 0.02 - (i.safe - 100) * 0.03, -3, 3);
    var mv = Math.round(S.pop * 0.0005 * att);
    i.moved += mv; i.pop += mv; i.rb += mv / S.pop * 100 * 0.6;
    if (g.t % 4 === 3) {
      var dl = i.rb / 100 * S.gf; i.fund += dl;
      if (g.mech.rainy) i.fund += 0.005 * S.gf;
      g.news.push({k: dl >= 0 ? "good" : "bad", h: "Year " + (Math.floor(g.t / 4) + 1) + " closes " + (Math.abs(dl) < 1 ? "with the books balanced" : dl > 0 ? "with a surplus of " + money(dl) : "with a deficit of " + money(-dl)),
        x: "The rainy-day fund is now " + money(i.fund) + "."});
    }
    // fixes that weren't locked in fade
    Object.keys(g.proj).forEach(function (k) {
      var p = g.proj[k];
      if (p.s === 3 && !p.lock && !p.faded && g.t >= p.at + 6) {
        addFx(g, p.fx, -0.5); p.faded = true;
        g.news.push({k: "bad", h: D.projects[k].name + ": the old steps crept back", x: "Nobody repealed the old process, so agencies drifted back to it. Half the benefit is gone. If it can quietly go back, it will."});
      }
    });
    // pushback
    var c = concerns(g), ap = approval(g);
    var angry = [], furious = [];
    D.blocs.forEach(function (b) { var m = mood(g, b.id, c); if (m < 25) furious.push(b); else if (m < 35) angry.push(b); });
    furious.forEach(function (b) {
      g.rel = Math.max(-20, g.rel - 1.5);
      g.news.push({k: "bad", h: BM[b.id].name + " rally at the statehouse", x: "Thousands of them. Lawmakers notice: your support in the legislature slips."});
    });
    if (angry.length) g.news.push({k: "warn", h: "Grumbling: " + angry.map(function (b) { return b.name.toLowerCase(); }).join(", "), x: "Letters, calls, angry posts. Below 25 it turns into protests."});
    if (S.fl.ref || S.fl.ini) {
      var petAt = g.mech.hardpet ? 15 : 22;
      g.decs.forEach(function (d, n) {
        if (!d.ok || d.rep || !d.hurt || d.blocked || d.exp) return;
        var hm = mood(g, d.hurt, c), name = dName(g, d);
        if (d.pet == null && hm < petAt) {
          d.pet = g.t + 2;
          g.news.push({k: "bad", h: BM[d.hurt].name + " start a petition to repeal your " + name.toLowerCase() + " law",
            x: "In " + S.n + " voters can put a law on the ballot to repeal it. The vote comes in two seasons, unless they cool off. Ohio voters repealed the union law SB 5 that way in 2011, 62% to 38%."});
        } else if (d.pet != null && !d.petDone && g.t >= d.pet) {
          d.petDone = true;
          if (hm < 30) {
            addFx(g, d.fx, -1); d.rep = true; if (d.a) { g.ag[d.a] = "repealed"; mechOff(g, D.agenda[d.a]); }
            g.news.push({k: "bad", h: "Voters repeal your " + name.toLowerCase() + " law", x: "The repeal passed. What it did is undone, and anything still coming from it won't happen."});
          } else g.news.push({k: "good", h: "The repeal of your " + name.toLowerCase() + " law fails", x: BM[d.hurt].name + " cooled off before the vote."});
        }
      });
    }
    if (S.fl.recall) {
      if (g.recallAt >= 0 && g.t >= g.recallAt) {
        if (ap < 45) g.over = "recall";
        else g.news.push({k: "good", h: "You survive the recall", x: "With " + Math.round(ap) + "% behind you, the recall fails."});
        g.recallAt = -1; g.recallW = 0;
      } else if (ap < 38) {
        g.recallW++;
        if (g.recallW >= 2 && g.recallAt < 0) {
          g.recallAt = g.t + 1;
          g.news.push({k: "bad", h: "A recall election is on the ballot next season", x: S.n + " lets voters recall a governor. Get above 45% by then or you're out."});
        }
      } else g.recallW = 0;
    } else if (ap < 28 && legBase(g) + g.rel < 30) g.over = "impeach";
    var u = unrest(g);
    g.unrestN = u >= 30 ? g.unrestN + 1 : 0;
    if (u >= 30 && !g.over) g.news.push({k: "bad", h: "Unrest is spreading", x: "Several groups are in the streets. Two seasons of this and you lose control of the state."});
    if (g.unrestN >= 2 && !g.over) g.over = "revolt";
    if (!g.over && g.t === D.turns - 1) g.over = ap >= 50 ? "won" : "lost";
    g.hist.push(ap);
    if (g.over) { g.screen = "end"; return; }
    snapMoods(g);
    g.t += 1;
    var due = g.q.filter(function (x) { return x.at <= g.t; });
    g.q = g.q.filter(function (x) { return x.at > g.t; });
    due.forEach(function (x) { fire(g, x); });
    draw(g);
  }

  var E = {newGame: newGame, choose: choose, act: act, endSeason: endSeason, approval: approval, mood: mood, legNow: legNow,
    support: support, unrest: unrest, projStep: projStep, nextStep: nextStep, impact: impact, ripSum: ripSum, propose: propose,
    agVote: agVote, agOpen: agOpen, pathOk: pathOk, ballotYes: ballotYes, ballotCost: ballotCost, scaled: scaled, scaledB: scaledB, T: T};
  W.SHE = E;
  if (typeof document === "undefined") return;

  /* ------------------------------------------------------------ interface */
  var root = document.getElementById("statehouse");
  if (!root) return;
  var G = null, pick = {st: null, party: null};

  function save() { try { if (G) localStorage.setItem(KEY, JSON.stringify(G)); else localStorage.removeItem(KEY); } catch (e) {} }
  function load() {
    try {
      var s = localStorage.getItem(KEY);
      if (s) {
        var g = JSON.parse(s);
        if (g && g.v === 1 && D.states[g.st]) {
          // Terms saved before the agenda existed pick it up where they are.
          if (!g.ag) { g.ag = {}; g.agT = -1; g.mech = {}; }
          if (g.stats && g.stats.agenda == null) g.stats.agenda = 0;
          return g;
        }
      }
    } catch (e) {}
    return null;
  }
  function gc(path) { try { if (W.goatcounter && W.goatcounter.count) W.goatcounter.count({path: path, title: "Statehouse", event: true}); } catch (e) {} }

  function fxVal(k, v) {
    if (k === "un") return sign(v, 2) + " pts";
    if (k === "inc") return sign(v, 1) + "%";
    if (k === "rb") return sign(v, 1) + " pts";
    if (k === "fund") return (v >= 0 ? "+" : "") + money(v);
    return sign(v, 1);
  }
  function chips(fx) {
    var out = [];
    for (var k in fx) {
      var v = fx[k]; if (Math.abs(v) < 0.005 || !FXL[k]) continue;
      var good = v * BETTER[k] > 0;
      out.push('<li class="' + (good ? "up" : "down") + '"><span>' + FXL[k] + " " + fxVal(k, v) + '</span> <span class="sr">' + (good ? "(better)" : "(worse)") + "</span></li>");
    }
    return out.length ? '<ul class="sh-chips">' + out.join("") + "</ul>" : "";
  }
  function reacts(b) {
    var ks = Object.keys(b).filter(function (k) { return Math.abs(b[k]) >= 0.5; }).sort(function (x, y) { return b[y] - b[x]; });
    if (!ks.length) return "";
    return '<ul class="sh-reacts">' + ks.map(function (k) {
      var v = b[k], word = v >= 6 ? "love it" : v > 0 ? "like it" : v <= -6 ? "hate it" : "dislike it";
      return '<li class="' + (v > 0 ? "up" : "down") + '">' + icon(BM[k].icon) + "<span>" + esc(BM[k].name) + " " + word + " (" + sign(v, 0) + ")</span></li>";
    }).join("") + "</ul>";
  }
  function whoHTML(g, fx, b, lfx, lb, cap) {
    var S = st(g), im = impact(g, fx, b), rows = im.rows.filter(function (r) { return Math.abs(r.d) >= 0.5; }).sort(function (x, y) { return y.n - x.n; });
    var quiet = im.rows.filter(function (r) { return Math.abs(r.d) < 0.5; }).map(function (r) { return BM[r.id].name.toLowerCase(); });
    var later = null;
    if (lfx && (Object.keys(lfx).length || Object.keys(lb).length)) later = impact(g, merge(merge({}, fx), lfx), merge(merge({}, b), lb));
    if (!rows.length && !later) return '<p class="sm sh-who0">No group would notice much either way.</p>';
    var h = '<div class="tablewrap"><table class="sh-who"><caption>' + esc(cap || "Who it moves if it passes") + ', out of ' + people(S.tv) + ' voters</caption><thead><tr>' +
      '<th scope="col">Group</th><th scope="col">Voters</th><th scope="col">Mood</th><th scope="col">Votes won or lost</th></tr></thead><tbody>';
    rows.forEach(function (r) {
      h += '<tr class="' + (r.n > 0 ? "up" : "down") + '"><th scope="row">' + icon(BM[r.id].icon) + esc(BM[r.id].name) + '</th><td>' + people(r.v) + "</td><td>" + sign(r.d, 0) +
        '</td><td>' + votes(r.n) + "</td></tr>";
    });
    h += "</tbody><tfoot>";
    var pts = function (n) { return " (" + sign(n / S.tv * 100, 1) + " approval)"; };
    h += '<tr class="' + (im.net >= 0 ? "up" : "down") + '"><th scope="row" colspan="3">Net right away</th><td>' + votes(im.net) + pts(im.net) + "</td></tr>";
    if (later) h += '<tr class="' + (later.net >= 0 ? "up" : "down") + '"><th scope="row" colspan="3">Net once what follows arrives</th><td>' + votes(later.net) + pts(later.net) + "</td></tr>";
    h += "</tfoot></table></div>";
    if (quiet.length && rows.length) h += '<p class="sm sh-quiet">Barely moved: ' + esc(quiet.join(", ")) + ".</p>";
    return h;
  }
  function srcLinks(list) {
    if (!list || !list.length) return "";
    var seen = {};
    return '<p class="sh-src">Research: ' + list.filter(function (k) { if (seen[k] || !D.src[k]) return false; seen[k] = 1; return true; }).map(function (k) {
      var s = D.src[k];
      return '<a href="' + esc(s.u) + '" rel="noopener" target="_blank">' + esc(s.t) + '<span class="sr"> (opens in a new tab)</span></a> (' + esc(s.f) + ")";
    }).join("; ") + "</p>";
  }
  function moodWord(m) { return m >= 65 ? "Happy" : m >= 50 ? "Okay" : m >= 35 ? "Uneasy" : m >= 25 ? "Angry" : "Furious"; }
  function meter(v, label) {
    return '<span class="sh-meter" role="img" aria-label="' + esc(label) + '"><span style="width:' + clamp(v, 0, 100).toFixed(0) + '%"></span></span>';
  }
  function legLine(S) {
    if (S.c === "NE") return "Officially nonpartisan; most of the 49 senators are Republicans";
    if (S.leg === "split") return "Split: neither party controls both chambers";
    return LEG[S.leg] + " control both chambers" + (S.sup ? (S.sup === S.leg ? ", with a veto-proof supermajority" : "") : "");
  }

  /* --- setup screen */
  function setupHTML() {
    var saved = load(), h = "";
    h += '<div class="sh-title">' + icon("ballot") + '<h2 id="sh-h" tabindex="-1">Statehouse</h2><p>Four years. One real state. Every choice has a second and third act.</p></div>';
    if (saved && !saved.over) {
      var SS = D.states[saved.st];
      h += '<div class="after sh-cont"><p><b>You have a term in progress:</b> ' + PARTY[saved.party] + " governor of " + esc(SS.n) + ", " + when(saved.t) +
        '.</p><p><button class="btn gold" data-a="continue">Continue your term</button></p></div>';
    }
    h += '<h3 id="sh-pick-st">1. Pick a state</h3><div class="sh-map" role="group" aria-labelledby="sh-pick-st">';
    Object.keys(D.states).forEach(function (c) {
      var S = D.states[c];
      h += '<button type="button" class="sh-tile' + (pick.st === c ? " on" : "") + '" style="grid-row:' + (S.tile[0] + 1) + ";grid-column:" + (S.tile[1] + 1) +
        '" data-a="pickst" data-v="' + c + '" aria-pressed="' + (pick.st === c) + '" aria-label="' + esc(S.n) + '">' + c + "</button>";
    });
    h += '</div><p><label for="sh-sel">Or pick from a list: </label><select id="sh-sel" data-a="sel"><option value="">Choose a state</option>';
    Object.keys(D.states).sort(function (a, b) { return D.states[a].n < D.states[b].n ? -1 : 1; }).forEach(function (c) {
      h += '<option value="' + c + '"' + (pick.st === c ? " selected" : "") + ">" + esc(D.states[c].n) + "</option>";
    });
    h += "</select></p>";
    if (pick.st) {
      var S = D.states[pick.st];
      h += '<div class="card sh-glance"><h4>' + esc(S.n) + " at a glance</h4><ul>" +
        "<li>" + comma(S.pop) + " people; median household income $" + comma(S.mhi) + "</li>" +
        "<li>2024: " + (S.p24 >= 0 ? "Trump by " + S.p24.toFixed(1) : "Harris by " + (-S.p24).toFixed(1)) + " points</li>" +
        "<li>Legislature: " + esc(legLine(S)) + "</li>" +
        "<li>Voters can " + [S.fl.ini ? "pass laws by initiative" : null, S.fl.ref ? "repeal laws by referendum" : null, S.fl.recall ? "recall the governor" : null].filter(Boolean).join(", ").replace(/, ([^,]*)$/, " and $1").replace(/^$/, "do none of those things: no initiative, referendum or recall") + "</li></ul></div>";
    }
    h += '<h3 id="sh-pick-p">2. Pick your party</h3><div class="opts" role="radiogroup" aria-labelledby="sh-pick-p">';
    ["R", "D", "L", "I"].forEach(function (p) {
      var extra = "";
      if (pick.st) {
        var tg = newGame(pick.st, p);
        extra = " <span class=\"sm\">You'd start at " + Math.round(approval(tg)) + "% approval, and a typical bill would get " + legBase(tg) + " of 100 votes in the legislature (50 passes).</span>";
      }
      h += '<label class="opt"><input type="radio" name="sh-party" value="' + p + '" data-a="party"' + (pick.party === p ? " checked" : "") + "> <span><b>" + PARTY[p] + "</b>" + extra + "</span></label>";
    });
    h += '</div><p class="sm">Same state, same party, same choices: same result. Nothing here is left to chance.</p>';
    h += '<p><button class="btn gold" data-a="start"' + (pick.st && pick.party ? "" : " disabled") + ">Take the oath</button></p>";
    return h;
  }

  /* --- briefing */
  function briefHTML(g) {
    var S = st(g), c = concerns(g), h = "";
    h += '<h2 id="sh-h" tabindex="-1">' + icon("flag") + " " + PARTY[g.party] + " governor of " + esc(S.n) + "</h2>";
    h += '<p class="situ">Here\'s what you\'re walking into. Every number is real and sourced below the game.</p>';
    h += '<div class="grid sh-facts">';
    h += '<div class="card"><h3>' + icon("people") + " The people</h3><ul>" +
      "<li>" + comma(S.pop) + " residents, median age " + S.age + "</li><li>" + S.o65 + "% are 65 or older</li><li>" + S.urb + "% live in urban areas</li>" +
      "<li>" + S.own + "% own their home</li><li>Median household income $" + comma(S.mhi) + "; " + S.pov + "% in poverty</li></ul></div>";
    h += '<div class="card"><h3>' + icon("chart") + " The economy</h3><ul>" +
      "<li>Unemployment " + S.un.toFixed(1) + "%</li><li>" + S.uni + "% of workers in a union</li>" +
      "<li>Top income tax rate: " + (S.it > 0 ? S.it + "%" + (S.flat ? " (flat)" : "") : "none") + "</li><li>State sales tax " + S.sales + "%</li>" +
      "<li>Minimum wage $" + S.mw.toFixed(2) + "</li></ul></div>";
    h += '<div class="card"><h3>' + icon("dollar") + " The budget</h3><ul>" +
      "<li>General fund: " + money(S.gf) + " a year</li><li>Rainy-day fund: " + money(S.fund) + " (" + S.rainy + "% of a year's spending)</li></ul>" +
      '<h3>' + icon("ballot") + " The politics</h3><ul><li>2024: " + (S.p24 >= 0 ? "Trump by " + S.p24.toFixed(1) : "Harris by " + (-S.p24).toFixed(1)) + " points</li>" +
      "<li>Legislature: " + esc(legLine(S)) + "</li><li>A typical bill starts with " + legNow(g) + " of 100 votes before you pick a side; 50 passes</li></ul></div>";
    h += "</div>";
    h += '<h3>' + icon("gavel") + " The rules of the game in " + esc(S.n) + "</h3><ul class=\"sh-rules\">";
    h += "<li>" + (S.fl.ref || S.fl.ini ? "Voters can put a law you pass on the ballot and repeal it. Push a group too hard and they will." : "Voters can't repeal your laws at the ballot. The legislature is the only check.") + "</li>";
    h += "<li>" + (S.fl.ini ? "Voters can also pass laws you refuse to, by initiative. Ignoring a popular idea doesn't make it go away." : "There's no citizen initiative: if you won't act, nobody else can.") + "</li>";
    h += "<li>" + (S.fl.recall ? "Voters can recall you. Two bad seasons under 38% puts a recall on the ballot." : "There's no recall. Lose nearly everyone and the legislature can still impeach you.") + "</li>";
    h += "<li>Cannabis is " + esc(S.v.canshort) + ". Medicaid " + (S.fl.med ? "was expanded" : "was never expanded") + ". " + (S.fl.rtw ? "It's a right-to-work state." : "It isn't a right-to-work state.") +
      (S.fl.groc ? " Groceries are taxed." : "") + "</li></ul>";
    h += '<h3>' + icon("people") + " Who lives here, and what they punish</h3><div class=\"tablewrap\"><table class=\"sh-tbl\"><caption>Voting groups in " + esc(S.n) +
      ', sized from the state\'s data</caption><thead><tr><th scope="col">Group</th><th scope="col">Voters</th><th scope="col">How they feel about you</th><th scope="col">What they punish</th></tr></thead><tbody>';
    D.blocs.slice().sort(function (a, b) { return S.sh[b.id] - S.sh[a.id]; }).forEach(function (b) {
      var m = mood(g, b.id, c);
      h += '<tr><th scope="row">' + icon(b.icon) + " " + esc(b.name) + "</th><td>" + people(voters(g, b.id)) + " (" + Math.round(S.sh[b.id] * 100) + "%)</td><td>" + Math.round(m) + " " + moodWord(m) + "</td><td>" + esc(b.punish) + "</td></tr>";
    });
    h += "</tbody></table></div>";
    h += '<p class="sm">Group sizes are shares of the ' + people(S.tv) + " people who voted for president in " + esc(S.n) + " in 2024. When a group's mood moves 1 point, about 1% of that group changes its mind about you.</p>";
    h += '<div class="after"><p><b>How you win:</b> be above 50% approval when voters decide at the end of Year 4. Each season you make one big decision, can push one proposal from your agenda, and get ' + D.days +
      ' days on the calendar. Money buys a quick bump that fades. Time spent showing up, working the legislature and fixing one system completely keeps paying.</p></div>';
    h += '<p><button class="btn gold" data-a="begin">Start Year 1</button> <button class="btn ghost" data-a="quit">Pick a different state</button></p>';
    return h;
  }

  /* --- one season */
  function sideHTML(g) {
    var S = st(g), i = g.ind, c = concerns(g), h = "";
    h += '<h3>' + icon("chart") + " " + esc(S.n) + "</h3><ul class=\"sh-ind\">";
    var rows = [
      ["Unemployment", i.un.toFixed(1) + "%", i.un - S.un, "un", 2],
      ["Household income", sign(i.inc, 1) + "% since you took office", i.inc, "inc", 1],
      ["Cost of living", Math.round(i.cost) + " (100 when you started)", i.cost - 100, "cost", 1],
      ["Tax burden", Math.round(i.tax) + " (100 when you started)", i.tax - 100, "tax", 1],
      ["Public services", Math.round(i.serv) + " (100 when you started)", i.serv - 100, "serv", 1],
      ["Crime", Math.round(i.safe) + " (100 when you started)", i.safe - 100, "safe", 1],
      ["Liberty score", Math.round(i.free) + " (" + S.free0 + " when you started)", i.free - S.free0, "free", 1],
      ["Yearly budget", Math.abs(i.rb) < 0.05 ? "balanced" : Math.abs(i.rb).toFixed(1) + "% " + (i.rb > 0 ? "surplus" : "deficit"), i.rb, "rb", 1],
      ["Rainy-day fund", money(i.fund), i.fund - S.fund, "fund", 0],
      ["Net movers", (i.moved >= 0 ? "+" : "−") + comma(Math.abs(i.moved)) + " people", i.moved, "moved", 0]];
    rows.forEach(function (r) {
      var d = r[2], good = d * BETTER[r[3]] > 0.0001, bad = d * BETTER[r[3]] < -0.0001;
      h += '<li class="' + (good ? "up" : bad ? "down" : "") + '"><span class="k">' + r[0] + '</span> <span class="v">' + r[1] + "</span>" +
        (good ? ' <span class="sr">(better than when you started)</span>' : bad ? ' <span class="sr">(worse than when you started)</span>' : "") + "</li>";
    });
    h += '</ul><h3>' + icon("people") + " The people</h3><ul class=\"sh-blocs\">";
    D.blocs.slice().sort(function (a, b) { return S.sh[b.id] - S.sh[a.id]; }).forEach(function (b) {
      var m = mood(g, b.id, c), dm = m - (g.prev[b.id] == null ? m : g.prev[b.id]);
      h += "<li>" + icon(b.icon) + '<span class="nm">' + esc(b.name) + ' <span class="sm">' + people(voters(g, b.id)) + " voters</span></span>" +
        meter(m, b.name + ": " + Math.round(m) + " out of 100") + '<span class="mv">' + Math.round(m) + " " + moodWord(m) +
        (Math.abs(dm) >= 1 ? ' <span class="' + (dm > 0 ? "up" : "down") + '">(' + sign(dm, 0) + " this season)</span>" : "") + "</span></li>";
    });
    h += '</ul><h3>' + icon("layers") + " Systems to fix</h3><ul class=\"sh-proj\">";
    Object.keys(D.projects).forEach(function (k) {
      var p = g.proj[k], P = D.projects[k];
      var s = p.faded ? "Faded: the old steps crept back" : p.lock ? "Fixed completely and locked in" : STEP[p.s];
      if (p.s === 3 && !p.shown) s += "; results not shown yet";
      h += "<li>" + icon(P.icon) + "<span><b>" + esc(P.name) + ":</b> " + s + "</span></li>";
    });
    h += "</ul>";
    if (g.decs.length) {
      h += '<details class="sh-log"><summary>Your decisions so far</summary><ol>';
      g.decs.forEach(function (d) {
        h += "<li>" + when(d.t) + ": " + esc(stop(dName(g, d))) + " " + esc(dLabel(d)) + stateTag(d) + "</li>";
      });
      h += "</ol></details>";
    }
    return h;
  }

  function stateTag(d) {
    return (d.pend ? " (on the ballot)" : d.ok ? "" : d.yes != null ? " (voters said no)" : " (failed)") + (d.rep ? " (repealed by voters)" : "") + (d.blocked ? " (blocked by a judge)" : "") + (d.exp ? " (expired)" : "");
  }
  function legHint(g, s, need, reserve) {
    for (var n = 1; n <= g.days - (reserve || 0); n++) {
      if (s + Math.min(T.leg * n, T.relCap - g.rel) >= need) return " Spend " + n + " day" + (n > 1 ? "s" : "") + " working the legislature first and it passes.";
    }
    return "";
  }
  function optHTML(g, o, n) {
    var fx = scaled(g, o.fx || {}, o.sc), b = scaledB(g, o.b || {}, o.bs, 1), rs = ripSum(g, o), im = impact(g, fx, b);
    var h = '<li class="sh-o"><button type="button" class="sh-pick" data-a="choose" data-v="' + n + '"><b>' + esc(o.l) + "</b><span>" + esc(tpl(g, o.s)) + "</span>";
    h += '<span class="sh-net ' + (im.net >= 0 ? "up" : "down") + '">Net: ' + votes(im.net) + " votes" + (o.how === "bill" || o.how === "budget" ? " if it passes" : "") + "</span>";
    if (o.how === "bill" || o.how === "budget") {
      var s = support(g, o);
      h += '<span class="sh-how ' + (s >= 50 ? "up" : "down") + '">' + (o.how === "budget" ? "Budget" : "Bill") + ": " + s + " of 100 votes, 50 to pass. " + (s >= 50 ? "It passes." : "It fails.");
      if (s < 50) h += legHint(g, s, 50, 0);
      h += "</span>";
    } else if (o.how === "order") h += '<span class="sh-how">Executive order: no vote needed.</span>';
    else h += '<span class="sh-how">No action.</span>';
    h += "</button>";
    h += '<div class="sh-prev">' + chips(fx) + whoHTML(g, fx, b, rs.fx, rs.b);
    if (o.adv) h += '<p class="sm">' + icon("layers") + " Moves the " + esc(D.projects[o.adv].name) + " fix to passed. You still have to build it.</p>";
    if (o.then) h += '<p class="sm">Expect this to come back next season.</p>';
    var rips = (o.rip || []).filter(function (r) { return cond(g, r["if"]); });
    if (rips.length || o.court) {
      h += "<details><summary>What tends to follow</summary><ul class=\"sh-rips\">";
      rips.forEach(function (r) {
        h += "<li><b>" + (r.o === 2 ? "Second" : "Third") + " order, about " + r.t + " season" + (r.t > 1 ? "s" : "") + " later:</b> " + esc(tpl(g, r.h)) + ". " + esc(tpl(g, r.x)) + chips(scaled(g, r.fx || {}, r.sc)) + "</li>";
      });
      if (o.court) h += "<li><b>Second order, about 2 seasons later:</b> A judge may block an order like this.</li>";
      h += "</ul></details>";
    }
    var all = (o.src || []).slice();
    (o.rip || []).forEach(function (r) { (r.src || []).forEach(function (k) { all.push(k); }); });
    h += srcLinks(all) + "</div></li>";
    return h;
  }

  function decidedHTML(g) {
    var d = g.decs[g.dec], c = D.cards[d.c], o = c.o[d.o], h = '<div class="after sh-done" role="status">';
    if (d.ok) {
      h += "<p><b>" + esc(o.l) + ".</b> " + (o.how === "bill" ? "It passed with " + d.sup + " of 100 votes." : o.how === "budget" ? "Your budget passed with " + d.sup + " of 100 votes." :
        o.how === "order" ? "You signed the executive order." : "You let it be.") + "</p>" + chips(d.fx) + reacts(d.b);
      var n = g.q.filter(function (x) { return x.d === g.dec; }).length;
      if (n) h += '<p class="sm">' + n + " more effect" + (n > 1 ? "s are" : " is") + " still coming from this decision.</p>";
      if (d.adv) h += '<p class="sm">' + icon("layers") + " The " + esc(D.projects[d.adv].name) + " fix passed. Spend a day to build it.</p>";
    } else if (d.shut) {
      h += "<p><b>Your budget failed: " + d.sup + " of 100 votes, and it needed 50.</b> The government shut down for a week until the legislature passed its own. Everyone is a little mad at you.</p>";
    } else {
      h += "<p><b>It failed: " + d.sup + " of 100 votes, and it needed 50.</b> Nothing changed, except who's mad at you for trying.</p>" + reacts(d.b);
    }
    return h + "</div>";
  }

  function calHTML(g) {
    var h = '<section class="sh-cal" aria-labelledby="sh-cal-h"><h3 id="sh-cal-h">' + icon("clock") + " Your calendar: " + g.days + " day" + (g.days === 1 ? "" : "s") + " left this season</h3>";
    if (g.dayLog.length) {
      h += '<ol class="sh-daylog">' + g.dayLog.map(function (x) { return '<li class="' + (x.ok ? "" : "down") + '">' + esc(x.m) + "</li>"; }).join("") + "</ol>";
    }
    if (g.days > 0) {
      var dis = g.days > 0 ? "" : " disabled";
      h += '<div class="sh-acts">';
      h += '<div class="sh-act"><h4>' + icon("people") + ' Show up for a group</h4><p>Trust +' + T.show + ' with them that grows ' + Math.round((T.trGrow - 1) * 100) + '% every season, up to +' + T.trCap + '.</p><p><label for="sh-who" class="sr">Which group</label><select id="sh-who">';
      D.blocs.forEach(function (b) { h += '<option value="' + b.id + '">' + esc(b.name) + "</option>"; });
      h += '</select> <button type="button" class="btn" data-a="show"' + dis + ">Spend a day</button></p></div>";
      h += '<div class="sh-act"><h4>' + icon("handshake") + ' Work the legislature</h4><p>+' + T.leg + ' votes on every bill, and relationships grow ' + Math.round((T.relGrow - 1) * 100) + '% a season, up to +' + T.relCap + '. Now: ' + legNow(g) +
        ' of 100 votes for a typical bill.</p><p><button type="button" class="btn" data-a="leg"' + dis + ">Spend a day</button></p></div>";
      h += '<div class="sh-act"><h4>' + icon("coins") + " Raise money</h4><p>War chest: " + g.chest + '. Money pays for ads.</p><p><button type="button" class="btn" data-a="money"' + dis + ">Spend a day</button></p></div>";
      h += '<div class="sh-act"><h4>' + icon("megaphone") + " Run ads</h4><p>Uses 1 from the war chest: +" + T.ad + " with everyone, but " + Math.round((1 - T.adKeep) * 100) + "% of it fades each season.</p><p><button type=\"button\" class=\"btn\" data-a=\"ads\"" +
        (g.chest < 1 ? " disabled" : dis) + ">" + (g.chest < 1 ? "Raise money first" : "Spend a day") + "</button></p></div>";
      h += '<div class="sh-act"><h4>' + icon("torch") + ' Give a freedom speech</h4><p>Inspiring. Changes nothing for anyone.</p><p><button type="button" class="btn" data-a="speech"' + dis + ">Spend a day</button></p></div>";
      var fixes = Object.keys(D.projects).filter(function (k) { return nextStep(g, k); });
      if (fixes.length) {
        h += '<div class="sh-act wide"><h4>' + icon("layers") + ' Fix one system completely</h4><p>Map it, pass it, build it, lock it in. A fix that\'s only half done does nothing.</p><p><label for="sh-fix" class="sr">Which system</label><select id="sh-fix">';
        fixes.forEach(function (k) { h += '<option value="' + k + '">' + esc(D.projects[k].name) + ": " + esc(nextStep(g, k)) + "</option>"; });
        h += '</select> <button type="button" class="btn gold" data-a="fix"' + dis + ">Spend a day</button></p></div>";
      }
      var shows = Object.keys(D.projects).filter(function (k) { return g.proj[k].s === 3 && !g.proj[k].shown; });
      if (shows.length) {
        h += '<div class="sh-act wide"><h4>' + icon("signpost") + ' Show the results</h4><p>Tell people what works now, not what you passed. Big trust boost with the groups it helped.</p><p><label for="sh-res" class="sr">Which fix</label><select id="sh-res">';
        shows.forEach(function (k) { h += '<option value="' + k + '">' + esc(D.projects[k].name) + "</option>"; });
        h += '</select> <button type="button" class="btn gold" data-a="results"' + dis + ">Spend a day</button></p></div>";
      }
      h += "</div>";
    }
    return h + "</section>";
  }

  /* --- the agenda */
  function agIds(g) { return st(g).ag.filter(function (id) { return D.agenda[id]; }); }
  function pathLine(g, a, p, can) {
    var v = agVote(g, a, p), need = agNeed(p), mm = agMult(p), net = impact(g, scaled(g, a.fx || {}, a.sc, mm[0]), scaledB(g, a.b || {}, a.bs, mm[1])).net;
    var lbl = PATHS[p][0], info = PATHS[p][1], st2 = "", good = true, dis = !can;
    if (p === "ballot") {
      var cost = ballotCost(g);
      st2 = "Polls: " + v + "% yes. Costs " + cost + " from the war chest" + (g.chest < cost ? ", and you have " + g.chest + "." : ".");
      good = v >= 50; if (g.chest < cost) dis = true;
    } else if (p === "order") st2 = "No vote needed.";
    else {
      good = v >= need;
      st2 = v + " of 100 votes, " + need + " needed. " + (good ? (p === "refer" ? "It goes to the voters." : "It passes.") : "It fails." + legHint(g, v, need, 1));
    }
    return '<li><button type="button" class="btn' + (good && !dis ? " gold" : "") + '" data-a="propose" data-v="' + a.id + '" data-p="' + p + '"' + (dis ? " disabled" : "") + ">" + esc(lbl) + "</button> " +
      '<span class="sh-pathinfo"><span class="' + (good ? "up" : "down") + '">' + esc(st2) + "</span> Net " + votes(net) + " votes. " + esc(info) + "</span></li>";
  }
  function agItemHTML(g, id, can) {
    var a = D.agenda[id], im = impact(g, scaled(g, a.fx || {}, a.sc), scaledB(g, a.b || {}, a.bs, 1));
    var paths = a.paths.filter(function (p) { return pathOk(g, a, p); });
    var main = paths[0], mv = agVote(g, a, main), sum;
    if (main === "refer") sum = "Needs " + T.referNeed + " votes to reach the ballot: " + mv + " now";
    else if (main === "ballot") sum = "Polls " + mv + "% yes";
    else sum = "Bill: " + mv + " of 100 votes";
    var stt = agStatus(g, id), tag = stt === "failed" ? " Failed before; you can try again." : stt === "expired" ? " Expired under its sunset clause." : stt === "repealed" ? " Repealed by voters." : stt === "blocked" ? " Blocked by a judge." : "";
    var h = '<li><details class="sh-agi" data-k="a-' + id + '"><summary><b>' + esc(tpl(g, a.ti)) + '</b> <span class="sh-agsum"><span class="' + (im.net >= 0 ? "up" : "down") + '">Net ' + votes(im.net) + " votes</span>; " + esc(sum) + "." + esc(tag) + "</span></summary>";
    // The details are built when the item is opened, so the page stays light with dozens of proposals.
    return h + '<div class="sh-agbody" data-id="' + id + '">' + (openK["a-" + id] ? agBodyHTML(g, id, can) : "") + "</div></details></li>";
  }
  function agBodyHTML(g, id, can) {
    var a = D.agenda[id], fx = scaled(g, a.fx || {}, a.sc), b = scaledB(g, a.b || {}, a.bs, 1), rs = ripSum(g, a);
    var paths = a.paths.filter(function (p) { return pathOk(g, a, p); });
    var h = "<p>" + esc(tpl(g, a.tx)) + "</p>" + chips(fx) + whoHTML(g, fx, b, rs.fx, rs.b);
    if (a.mech === "maps") h += '<p class="sm">' + icon("layers") + " Once the new maps are in, about a year after it passes, a typical bill would start at " + legBase(g, true) + " of 100 votes instead of " + legBase(g) + " (before your relationships and approval).</p>";
    if (a.mech === "regcut") h += '<p class="sm">' + icon("layers") + " Every system you haven't started fixing starts already mapped.</p>";
    if (a.mech === "rainy") h += '<p class="sm">' + icon("dollar") + " A budget hole only opens when the deficit passes 2.5% instead of 1.5%, and half a percent of the budget is banked every year.</p>";
    if (a.mech === "open") h += '<p class="sm">' + icon("signpost") + " Showing results earns +" + T.openRes + " more trust with every group.</p>";
    if (a.mech === "hardpet") h += '<p class="sm">' + icon("ballot") + " Groups would need to be much angrier to petition against your laws, and your own ballot measures would cost 2 from the war chest instead of 1.</p>";
    if (a.vadj) h += '<p class="sm">' + (a.vadj > 0 ? "Lawmakers like this one: +" + a.vadj + " votes." : "Lawmakers resist this one: " + a.vadj + " votes.") + (a.rel ? " Pushing it " + (a.rel > 0 ? "improves" : "hurts") + " your relationships with them (" + sign(a.rel, 0) + ")." : "") + "</p>";
    else if (a.rel) h += '<p class="sm">Pushing it ' + (a.rel > 0 ? "improves" : "hurts") + " your relationships with lawmakers (" + sign(a.rel, 0) + ").</p>";
    var rips = (a.rip || []).filter(function (r) { return cond(g, r["if"]); });
    if (rips.length) {
      h += '<details><summary>What tends to follow</summary><ul class="sh-rips">';
      rips.forEach(function (r) {
        h += "<li><b>" + (r.o === 2 ? "Second" : "Third") + " order, about " + r.t + " season" + (r.t > 1 ? "s" : "") + " later:</b> " + esc(tpl(g, r.h)) + ". " + esc(tpl(g, r.x)) + chips(scaled(g, r.fx || {}, r.sc)) + "</li>";
      });
      h += "</ul></details>";
    }
    var all = (a.src || []).slice();
    (a.rip || []).forEach(function (r) { (r.src || []).forEach(function (k) { all.push(k); }); });
    h += srcLinks(all);
    h += '<h5>How to get it done</h5><ul class="sh-paths">' + paths.map(function (p) { return pathLine(g, a, p, can); }).join("") + "</ul>";
    return h;
  }
  function agCan(g) { return g.agT !== g.t && g.days > 0; }
  function agendaHTML(g) {
    var ids = agIds(g), open = ids.filter(function (id) { return agOpen(g, id); }), used = g.agT === g.t, can = !used && g.days > 0;
    var h = '<section class="sh-agenda" aria-labelledby="sh-ag-h"><h3 id="sh-ag-h">' + icon("scroll") + " Your agenda: " + open.length + " proposals, one a season</h3>";
    h += "<p>The legislature takes up one proposal of yours a season, and pushing it takes a day. You have " + (D.turns - g.t) + " season" + (D.turns - g.t === 1 ? "" : "s") +
      " left, so you can't do them all. Each one shows who it moves, in voters, before you choose.</p>";
    if (used) {
      h += '<p class="after sh-agnote" tabindex="-1">' + esc(g.agM || "This season's floor time is used.") + " You can push another proposal next season.</p>";
    } else if (g.days <= 0) h += '<p class="sm">No days left this season. You can push a proposal next season.</p>';
    D.acats.forEach(function (ct) {
      var items = ids.filter(function (id) { return D.agenda[id].cat === ct[0]; });
      if (!items.length) return;
      var laws = items.filter(function (id) { return !agOpen(g, id); }), rest = items.filter(function (id) { return agOpen(g, id); });
      h += '<details class="sh-agc" data-k="c-' + ct[0] + '"><summary>' + icon(ct[2]) + " " + esc(ct[1]) + ' <span class="sm">(' + rest.length + " open" + (laws.length ? ", " + laws.length + " done or on the ballot" : "") + ")</span></summary><ul class=\"sh-agl\">";
      laws.forEach(function (id) {
        var d = null; g.decs.forEach(function (x) { if (x.a === id) d = x; });
        h += '<li class="sh-law">' + icon("halo") + " <b>" + esc(tpl(g, D.agenda[id].ti)) + ":</b> " + (agStatus(g, id) === "pend" ? "on the ballot next season" :
          "law since " + when(d.at != null ? d.at : d.t) + (d.p === "ballot" || d.p === "refer" ? ", passed by voters" : d.p === "order" ? ", by executive order" : d.p === "sunset" ? ", until its sunset" : "")) + "</li>";
      });
      rest.forEach(function (id) { h += agItemHTML(g, id, can); });
      h += "</ul></details>";
    });
    return h + "</section>";
  }

  function newsHTML(g) {
    if (!g.news.length) return "";
    var h = '<section class="sh-news" aria-labelledby="sh-news-h"><h3 id="sh-news-h">' + icon("scroll") + " Since last season</h3><ul>";
    g.news.forEach(function (n) {
      var tag = n.k === "rip" ? (n.o === 2 ? "Second-order effect" : "Third-order effect") : n.k === "good" ? "Good news" : n.k === "warn" ? "Warning" : "Trouble";
      h += '<li class="' + (n.k === "rip" ? "rip" : n.k) + '"><span class="badge ' + (n.k === "good" ? "yes" : n.k === "rip" ? "mid" : "no") + '">' + tag + "</span> <b>" + esc(n.h) + ".</b> " + esc(n.x);
      if (n.from) h += ' <span class="sm">From your choice in ' + esc(n.at) + ": " + esc(n.from) + ".</span>";
      h += (n.fx ? chips(n.fx) : "") + (n.b ? reacts(n.b) : "") + srcLinks(n.src) + "</li>";
    });
    return h + "</ul></section>";
  }

  function playHTML(g) {
    var S = st(g), c = D.cards[g.card], ap = approval(g), dap = ap - (g.prevAp == null ? ap : g.prevAp), h = "";
    h += '<div class="sh-bar"><h2 id="sh-h" tabindex="-1">' + when(g.t) + ' <span class="sm">' + PARTY[g.party] + " governor of " + esc(S.n) + "</span></h2>" +
      '<dl><div><dt>Approval</dt><dd>' + Math.round(ap) + "%" + (Math.abs(dap) >= 1 ? ' <span class="' + (dap > 0 ? "up" : "down") + '">(' + sign(dap, 0) + ")</span>" : "") +
      "</dd></div><div><dt>Legislature</dt><dd>" + legNow(g) + " of 100</dd></div><div><dt>War chest</dt><dd>" + g.chest + "</dd></div><div><dt>Seasons left</dt><dd>" + (D.turns - g.t) + "</dd></div></dl>" +
      meter(ap, "Approval " + Math.round(ap) + "%, 50% wins re-election") + "</div>";
    h += '<div class="sh-play"><div class="sh-main">' + newsHTML(g);
    h += '<section class="sh-card" aria-labelledby="sh-ct"><h3 id="sh-ct">' + icon(c.ic) + " " + esc(tpl(g, c.ti)) + '</h3><p class="situ">' + esc(tpl(g, c.tx)) + "</p>";
    if (g.dec === null) {
      h += '<p class="sm">Pick one. Each choice shows who it pleases, what it changes right away, and, if you open it, what tends to follow.</p><ol class="sh-opts">';
      c.o.forEach(function (o, n) { if (cond(g, o["if"])) h += optHTML(g, o, n); });
      h += "</ol>";
    } else h += decidedHTML(g);
    h += "</section>" + agendaHTML(g) + calHTML(g);
    h += '<p class="sh-end"><button type="button" class="btn gold" data-a="end"' + (g.dec === null ? " disabled" : "") + ">" +
      (g.dec === null ? "Decide first, then end the season" : g.t === D.turns - 1 ? "End the term: Election Day" : "End " + SEAS[g.t % 4]) + "</button>" +
      (g.dec !== null && g.days > 0 ? ' <span class="sm">You still have ' + g.days + " day" + (g.days > 1 ? "s" : "") + " on the calendar.</span>" : "") + "</p>";
    h += '<p class="sm"><button type="button" class="linkbtn" data-a="quit">Start over</button></p>';
    h += '</div><aside class="sh-side" aria-label="Your state">' + sideHTML(g) + "</aside></div>";
    return h;
  }

  /* --- the end */
  var ENDS = {
    recall: ["Recalled", "Voters removed you in a recall election."],
    impeach: ["Impeached", "You lost the voters and the legislature at the same time."],
    revolt: ["The state turned on you", "Protests every week. The legislature stripped your budget powers and both parties ran against you."],
    fixer: ["The System Fixer", "Re-elected. You fixed systems completely, locked them in and showed people what works now."],
    one: ["Re-elected, with something to show for it", "You finished a fix. Next term: lock in more and repeat what worked."],
    busy: ["The Benevolent Busybody", "Re-elected, but the state has more rules than when you started."],
    surv: ["The Survivor", "Re-elected. Not much changed, and maybe that was the point."],
    principled: ["The Principled Loser", "Lost, but the state is freer than you found it. The next governor inherits your work."],
    flail: ["The Flailer", "Lost. You started a lot of things and finished none of them."],
    bought: ["Bought, then forgotten", "Lost. Ads spiked, then faded, and you didn't build what lasts."],
    lost: ["One and done", "Voters went another way."]
  };
  function endKey(g) {
    var o = g.over, S = st(g), P = g.proj, ks = Object.keys(P);
    var done = ks.filter(function (k) { return P[k].s === 3; }).length, locked = ks.filter(function (k) { return P[k].lock; }).length;
    var started = ks.filter(function (k) { return P[k].s >= 2; }).length;
    if (o === "recall" || o === "impeach" || o === "revolt") return o;
    if (o === "won") return locked >= 2 ? "fixer" : done >= 1 ? "one" : g.ind.free < S.free0 - 2 ? "busy" : "surv";
    if (g.ind.free >= S.free0 + 8) return "principled";
    if (started >= 2 && done === 0) return "flail";
    if ((g.stats.ads || 0) > (g.stats.show || 0)) return "bought";
    return "lost";
  }
  function spark(g) {
    var w = 320, hh = 90, n = g.hist.length, pts = g.hist.map(function (v, i) {
      return (n > 1 ? i * (w - 20) / (n - 1) + 10 : 10).toFixed(1) + "," + (hh - 10 - v / 100 * (hh - 20)).toFixed(1);
    }).join(" ");
    var y50 = (hh - 10 - 0.5 * (hh - 20)).toFixed(1);
    return '<svg class="sh-spark" viewBox="0 0 ' + w + " " + hh + '" role="img" aria-label="Approval from ' + Math.round(g.hist[0]) + "% to " + Math.round(g.hist[n - 1]) +
      '% over your term; the dashed line is 50%."><line x1="10" x2="' + (w - 10) + '" y1="' + y50 + '" y2="' + y50 + '" class="l50"/><polyline points="' + pts + '"/></svg>';
  }
  function descD(g, d) { return d.a ? "“" + dName(g, d) + "”" : "“" + dLabel(d) + "” (" + dName(g, d).toLowerCase() + ")"; }
  function endHTML(g) {
    var S = st(g), k = endKey(g), E = ENDS[k], ap = approval(g), c = concerns(g), h = "";
    h += '<div class="sh-title end">' + icon(g.over === "won" ? "halo" : "ballot") + '<h2 id="sh-h" tabindex="-1">' + E[0] + "</h2><p>" + esc(E[1]) + "</p></div>";
    h += '<div class="grid sh-score"><div class="card"><h3>Your term in ' + esc(S.n) + "</h3>" + spark(g) + "<ul>" +
      "<li>Final approval: <b>" + Math.round(ap) + "%</b>" + (g.over === "won" || g.over === "lost" ? " (50% needed)" : "") + "</li>" +
      "<li>Liberty score: " + Math.round(g.ind.free) + " (started at " + S.free0 + ")</li>" +
      "<li>Unemployment: " + g.ind.un.toFixed(1) + "% (started at " + S.un.toFixed(1) + "%)</li>" +
      "<li>Rainy-day fund: " + money(g.ind.fund) + " (started at " + money(S.fund) + ")</li>" +
      "<li>Net movers: " + (g.ind.moved >= 0 ? "+" : "−") + comma(Math.abs(g.ind.moved)) + " people</li></ul></div>";
    var ks = Object.keys(g.proj), done = ks.filter(function (x) { return g.proj[x].s === 3; }), locked = ks.filter(function (x) { return g.proj[x].lock; });
    var st2 = g.stats, days = (st2.show || 0) + (st2.leg || 0) + (st2.money || 0) + (st2.ads || 0) + (st2.speech || 0) + (st2.fix || 0) + (st2.results || 0) + (st2.agenda || 0);
    h += '<div class="card"><h3>Where your time went</h3><ul>' +
      "<li>" + (st2.show || 0) + " days showing up for people</li><li>" + (st2.leg || 0) + " days working the legislature</li>" +
      "<li>" + (st2.money || 0) + " days raising money and " + (st2.ads || 0) + " running ads</li><li>" + (st2.speech || 0) + " freedom speeches</li>" +
      "<li>" + ((st2.fix || 0) + (st2.results || 0)) + " days fixing systems and showing results</li>" +
      "<li>" + (st2.agenda || 0) + " days pushing proposals from your agenda</li>" +
      "<li>" + (D.turns * D.days - days > 0 ? (g.over === "won" || g.over === "lost" ? D.turns * D.days - days : 0) + " days unused" : "No days wasted") + "</li>" +
      "<li>Systems fixed: " + done.length + " built, " + locked.length + " locked in</li></ul></div></div>";
    // what decided it
    h += "<h3>What decided it</h3><ul class=\"sh-why\">";
    var drops = D.blocs.map(function (b) { return {b: b, d: mood(g, b.id, c) - g.base[b.id], m: mood(g, b.id, c)}; }).sort(function (x, y) { return x.d - y.d; });
    var worst = drops[0], best = drops[drops.length - 1];
    function hurtBy(id, s) {
      var list = g.decs.map(function (d) { return {d: d, v: ((d.b[id] || 0) + (d.rb[id] || 0)) * s}; }).filter(function (x) { return x.v > 1; })
        .sort(function (a, b) { return b.v - a.v; }).slice(0, 2);
      return list.map(function (x) { return descD(g, x.d); }).join(" and ");
    }
    if (worst.d < -3) {
      var hb = hurtBy(worst.b.id, -1);
      h += "<li>You lost the most ground with <b>" + esc(worst.b.name.toLowerCase()) + "</b>, " + Math.round(S.sh[worst.b.id] * 100) + "% of voters: " + Math.round(-worst.d) + " points." +
        (hb ? " What did it: " + esc(hb) + "." : "") + "</li>";
    }
    if (best.d > 3) {
      var gb = hurtBy(best.b.id, 1);
      h += "<li>You gained the most with <b>" + esc(best.b.name.toLowerCase()) + "</b>: " + Math.round(best.d) + " points." + (gb ? " What did it: " + esc(gb) + "." : "") + "</li>";
    }
    if ((st2.ads || 0) > 0 || (st2.show || 0) > 0) {
      h += "<li>You spent " + (st2.ads || 0) + " days on ads and " + (st2.show || 0) + " showing up. " +
        ((st2.ads || 0) > (st2.show || 0) ? "Ads gave you quick bumps that were mostly gone by the next season. Showing up would still be paying." : "Trust you earned in Year 1 was still growing in Year 4.") + "</li>";
    }
    var startedN = ks.filter(function (x) { return g.proj[x].s >= 1; }).length;
    if (startedN > done.length) h += "<li>You started " + startedN + " fix" + (startedN === 1 ? "" : "es") + " and finished " + done.length + ". A half-built fix changes nothing for anyone.</li>";
    var faded = ks.filter(function (x) { return g.proj[x].faded; });
    if (faded.length) h += "<li>" + esc(faded.map(function (x) { return D.projects[x].name; }).join(" and ")) + " faded because you never locked it in.</li>";
    var fired2 = 0, fired3 = 0, pend = 0;
    g.decs.forEach(function (d, n) {
      var o = dItem(d);
      Object.keys(d.fired).forEach(function (ri) { if (o.rip[ri].o === 2) fired2++; else fired3++; });
    });
    pend = g.q.filter(function (x) { return x.d != null && !x.court; }).length;
    h += "<li>" + fired2 + " second-order and " + fired3 + " third-order effects hit during your term, and " + pend + " more were still coming when it ended. Your successor gets those.</li>";
    var fails = g.decs.filter(function (d) { return !d.ok && !d.pend && d.yes == null; }).length;
    if (fails) h += "<li>" + fails + " of your proposals failed in the legislature. Every vote count was on screen before you chose.</li>";
    var ags = g.decs.filter(function (d) { return d.a; }), agLaw = ags.filter(function (d) { return d.ok; }).length, byV = ags.filter(function (d) { return d.ok && (d.p === "ballot" || d.p === "refer"); }).length;
    var left = agIds(g).filter(function (id) { return agOpen(g, id); }).length;
    h += "<li>Your agenda: you pushed " + ags.length + " proposal" + (ags.length === 1 ? "" : "s") + " and " + agLaw + " became law" + (byV ? ", " + byV + " of them by a vote of the people" : "") + ". " +
      left + " were still waiting when your term ended. Nobody gets to all of them.</li>";
    var made = g.decs.filter(function (d) { return d.ok && d.net != null; });
    if (made.length) {
      var won = 0, lost = 0; made.forEach(function (d) { won += d.gain; lost += d.loss; });
      var worstD = made.slice().sort(function (x, y) { return x.net - y.net; })[0];
      h += "<li>Counting the voters: your choices won over about " + people(won) + " people and pushed away about " + people(lost) + ", for a net of " + votes(won - lost) + ".";
      if (worstD.net < 0 && worstD.loss > 2 * worstD.gain) h += " The most one-sided was " + esc(descD(g, worstD)) + ": about " + people(worstD.gain) + " won over, " + people(worstD.loss) + " lost.";
      h += "</li>";
    }
    h += "<li>Nothing here was random. Play " + esc(S.n) + " again as a " + PARTY[g.party] + " with the same choices and you'll get exactly this. Change the choices and you change the result.</li></ul>";
    // ripple map
    h += '<h3>Your ripple map</h3><p class="sm">Every decision, and what followed from it.</p><ol class="sh-map-list">';
    g.decs.forEach(function (d, n) {
      var o = dItem(d);
      h += "<li><b>" + when(d.t) + ": " + esc(stop(dName(g, d))) + "</b> " + esc(dLabel(d)) + (d.shut ? " (failed: shutdown)" : stateTag(d));
      if (d.ok && o.rip) {
        var items = [];
        o.rip.forEach(function (r, ri) {
          if (!cond(g, r["if"])) return;
          var state = d.fired[ri] != null ? "happened in " + when(d.fired[ri]) : d.rep || d.blocked || d.exp ? "cancelled" : "still coming after your term";
          items.push("<li>" + (r.o === 2 ? "Second" : "Third") + " order: " + esc(tpl(g, r.h)) + " <span class=\"sm\">(" + state + ")</span></li>");
        });
        if (items.length) h += "<ul>" + items.join("") + "</ul>";
      }
      h += "</li>";
    });
    h += "</ol>";
    // lessons
    var L = [];
    if ((st2.ads || 0) >= (st2.show || 0)) L.push(["Money spikes, then it fades.", "Time compounds. Each bit of effort builds on the last instead of starting over."]);
    else L.push(["Time compounds.", "The trust you earn early makes every later conversation easier."]);
    if (startedN > done.length || done.length === 0) L.push(["Pick one system. Fix it completely. Make it visible. Prove change is possible. Then repeat.", "Trust is built through results, not promises."]);
    if (faded.length) L.push(["If it can quietly go back, it will.", "Remove the old pathway, make the new one the default, track the outcome."]);
    if (done.length && done.some(function (x) { return !g.proj[x].shown; })) L.push(["Don't tell me what you passed. Tell me what works now.", "People judge outcomes: how long, how much, what if I mess up, can I figure it out."]);
    if (locked.length) L.push(["Prove it, then repeat it.", "Once one fix works, the method is the asset."]);
    if (made.some(function (d) { return d.net < 0 && d.loss > 2 * d.gain; })) L.push(["Count the voters, not just the votes.", "A bill can pass the legislature and still cost you more people than it wins. The numbers were on the card."]);
    L.push(["If it doesn't work in reality, it doesn't count.", "Not if it sounds good, not if it wins the argument. Only if it produces the outcome."]);
    h += '<h3>' + icon("book") + ' Lessons from <a href="../book.html">The Asymmetric Libertarian</a></h3><ul class="sh-lessons">' +
      L.slice(0, 4).map(function (x) { return "<li><b>" + esc(x[0]) + "</b> " + esc(x[1]) + "</li>"; }).join("") + "</ul>";
    h += '<p><button class="btn gold" data-a="again">Replay ' + esc(S.n) + " as a " + PARTY[g.party] + '</button> <button class="btn ghost" data-a="quit">Pick a new state</button></p>';
    return h;
  }

  /* --- render and events */
  function render(focus) {
    var h;
    if (!G) h = setupHTML();
    else if (G.screen === "brief") h = briefHTML(G);
    else if (G.over) h = endHTML(G);
    else h = playHTML(G);
    root.innerHTML = h;
    Object.keys(openK).forEach(function (k) { var x = root.querySelector('details[data-k="' + k + '"]'); if (x) x.open = true; });
    var f = focus && root.querySelector(focus);
    if (f) { if (!f.hasAttribute("tabindex") && !/^(BUTTON|SELECT|A|INPUT)$/.test(f.tagName)) f.setAttribute("tabindex", "-1"); f.focus(); }
  }
  function top() { var r = root.getBoundingClientRect(); if (r.top < 0) W.scrollTo(0, W.pageYOffset + r.top - 10); }

  // Remember which agenda sections are open, so a click doesn't fold them all back up.
  var openK = {};
  root.addEventListener("toggle", function (ev) {
    var k = ev.target && ev.target.getAttribute && ev.target.getAttribute("data-k");
    if (!k) return;
    if (ev.target.open) {
      openK[k] = 1;
      var body = k.slice(0, 2) === "a-" && ev.target.querySelector(".sh-agbody");
      if (body && !body.firstChild && G) body.innerHTML = agBodyHTML(G, body.getAttribute("data-id"), agCan(G));
    } else delete openK[k];
  }, true);
  root.addEventListener("click", function (ev) {
    var el = ev.target.closest("[data-a]");
    if (!el || el.disabled) return;
    var a = el.getAttribute("data-a"), v = el.getAttribute("data-v");
    if (a === "pickst") { pick.st = v; render('[data-a="pickst"][data-v="' + v + '"]'); return; }
    if (a === "party" || a === "sel") return;
    if (a === "continue") { G = load(); render("#sh-h"); top(); return; }
    if (a === "start") {
      if (!pick.st || !pick.party) return;
      G = newGame(pick.st, pick.party); save(); gc("statehouse-start-" + pick.st); render("#sh-h"); top(); return;
    }
    if (a === "begin") { G.screen = "play"; save(); render("#sh-h"); top(); return; }
    if (a === "quit") { G = null; openK = {}; save(); render("#sh-h"); top(); return; }
    if (a === "again") { var s = G.st, p = G.party; G = newGame(s, p); save(); render("#sh-h"); top(); return; }
    if (a === "choose") { choose(G, +v); save(); render(".sh-done"); return; }
    if (a === "propose") {
      var r = propose(G, v, el.getAttribute("data-p"));
      if (r) { gc("statehouse-agenda-" + v + "-" + el.getAttribute("data-p")); save(); render(".sh-agnote"); }
      return;
    }
    if (a === "end") {
      endSeason(G); save();
      if (G.over) gc("statehouse-end-" + G.over);
      render("#sh-h"); top(); return;
    }
    var arg = null;
    if (a === "show") arg = (root.querySelector("#sh-who") || {}).value;
    if (a === "fix") arg = (root.querySelector("#sh-fix") || {}).value;
    if (a === "results") arg = (root.querySelector("#sh-res") || {}).value;
    if (["show", "leg", "money", "ads", "speech", "fix", "results"].indexOf(a) >= 0) {
      if (act(G, a, arg)) { save(); render(".sh-daylog li:last-child"); }
    }
  });
  root.addEventListener("change", function (ev) {
    var el = ev.target;
    if (el.getAttribute("data-a") === "party") { pick.party = el.value; render('input[value="' + el.value + '"]'); }
    if (el.getAttribute("data-a") === "sel" && el.value) { pick.st = el.value; render("#sh-sel"); }
  });

  G = null;
  var saved = load();
  if (saved && saved.over) saved = null;
  render();
})();
