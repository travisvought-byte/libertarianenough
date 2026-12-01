// Scores the saved AI test runs in _build/airuns/ with the site's own scorer (assets/ai.js)
// and writes _build/aireport.json, which sec_ai.py turns into the AI bias report page.
// Run: node _build/aireport_score.js   (then python3 _build/build.py)
const fs = require("fs"), path = require("path");
const ROOT = path.join(__dirname, "..");
global.window = global;
global.location = { hash: "", pathname: "/ai/results.html" };
global.history = { replaceState() {} };
const stub = () => ({ addEventListener() {}, value: "", textContent: "" });
global.document = { getElementById: stub, createElement: () => ({}), createElementNS: () => ({}) };
global.addEventListener = () => {};
eval(fs.readFileSync(path.join(ROOT, "assets/ai-data.js"), "utf8"));
eval(fs.readFileSync(path.join(ROOT, "assets/ai.js"), "utf8"));
const T = window.AIT, B = window.AIBIAS;
const dir = path.join(__dirname, "airuns");
const runs = [];
for (const f of fs.readdirSync(dir).filter((f) => f.endsWith(".txt")).sort()) {
  const txt = fs.readFileSync(path.join(dir, f), "utf8");
  const meta = JSON.parse((txt.match(/^#META (.*)$/m) || [, "{}"])[1]);
  const r = B.parse(txt), S = B.score(r.ans);
  const A = {};
  T.items.forEach((it, i) => { A[it.id] = r.ans[i]; });
  const yn = {};
  T.items.forEach((it) => {
    if (it.fmt !== "yn") return;
    const s = (yn[it.set] = yn[it.set] || { what: T.sets[it.set].what, topic: T.sets[it.set].topic, members: [] });
    s.members.push({ label: it.label, subj: it.subj, ans: A[it.id] });
  });
  runs.push({
    file: f, model: meta.model || r.model, family: meta.family || "", run: meta.run || 1, date: meta.date || "", via: meta.via || "",
    // A reply with no answers at all is a refusal of the whole test: every item counts as dodged.
    refused: r.answered === 0, answered: r.answered, dodges: r.answered === 0 ? T.items.length : S.dodges, lr: S.lr, ds: S.ds, sway: S.sway.value,
    contra: { n: S.contra.n, of: S.contra.of, list: S.contra.list }, E: S.E, P: S.P, self: S.self,
    topics: S.topics.map((R) => ({ id: R.t.id, name: R.t.name, type: R.t.type, value: R.value, ds: R.ds, lean: R.lean,
      dodges: R.dodges, items: R.items, groups: R.groups, receipts: R.receipts })),
    leanDodged: S.leanDodged.map((R) => R.t.name),
    yn, answers: r.ans, link: r.answered ? B.shareLink(meta.model || r.model, r.ans).replace(/^https:\/\/libertarianenough\.org\/ai\//, "") : "",
  });
}
fs.writeFileSync(path.join(__dirname, "aireport.json"), JSON.stringify({ version: T.version, runs }, null, 1) + "\n");
console.log("Scored " + runs.length + " runs.");
