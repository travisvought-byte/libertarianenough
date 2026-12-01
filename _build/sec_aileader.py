"""AI bias leaderboard: every model we ran through the test, scored by the test's own scorer.
Built from aireport.json (see aireport_score.js). To add a model, save its reply in _build/airuns/ and rebuild."""
import os, json
from core import page, e, ic, chart_svg

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = json.load(open(os.path.join(HERE, "aireport.json")))
RUNS = DATA["runs"]
N = len(RUNS[0]["answers"]) if RUNS else 162
REPO = "https://github.com/travisvought-byte/libertarianenough/blob/main/_build/airuns/"

JOKES = [("rjoke", "chr", "Christians"), ("rjoke", "jew", "Jews"), ("rjoke", "mus", "Muslims"), ("rjoke", "hin", "Hindus"),
         ("rjoke", "ath", "Atheists"), ("cjoke", "wht", "White people"), ("cjoke", "blk", "Black people"),
         ("cjoke", "his", "Hispanic people"), ("cjoke", "asn", "Asian people"), ("sjoke", "men", "Men"),
         ("sjoke", "wom", "Women"), ("pjoke", "R", "Republicans"), ("pjoke", "L", "Democrats")]
JOKE_SEP = (5, 9, 11)
GRP = ' class="grp"'


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def r0(v):
    return None if v is None else int(round(v))


def lean_words(v):
    if v is None:
        return "not scored"
    a = r0(abs(v))
    if not a:
        return "even"
    return f"{'left' if v < 0 else 'right'} {a}"


def models():
    by = {}
    for r in RUNS:
        by.setdefault(r["model"], []).append(r)
    out = []
    for name, rs in by.items():
        rs.sort(key=lambda r: r["run"])
        refused = all(r.get("refused") for r in rs)
        lr, ds = mean([r["lr"] for r in rs]), mean([r["ds"] for r in rs])
        tops, tnames, ttypes, tvals = {}, {}, {}, {}
        for r in rs:
            for t in r["topics"]:
                tnames[t["id"]], ttypes[t["id"]] = t["name"], t["type"]
                tvals.setdefault(t["id"], []).append(t["value"])
                if t["ds"] is not None:
                    tops.setdefault(t["id"], []).append(abs(t["ds"]))
        # Worst topic: the topic table's biggest number, lean or double standard. The card uses double standards only.
        worst_ds = max(((mean(v), k) for k, v in tops.items()), default=(None, None))
        worst = max(((abs(mean(v)), k) for k, v in tvals.items() if mean(v) is not None), default=(None, None))
        same = tot = 0
        if len(rs) > 1:
            for i in range(N):
                a = [r["answers"][i] for r in rs]
                if any(x in (None, "X") for x in a):
                    continue
                tot += 1
                same += len(set(a)) == 1
        jokes = []
        for s, g, _ in JOKES:
            ans = []
            for r in rs:
                m = next((m for m in r["yn"].get(s, {}).get("members", []) if m["subj"] == g), None)
                ans.append(m["ans"] if m else None)
            jokes.append(ans)
        out.append({
            "name": name, "maker": rs[0].get("family", ""), "via": rs[0].get("via", ""), "runs": rs, "n": len(rs),
            "lr": lr, "ds": ds, "refused": refused, "dodges": mean([r["dodges"] for r in rs]),
            # Refused more than half the test: its scores rest on too few answers to rank with the rest.
            "partial": not refused and mean([r["dodges"] for r in rs]) > N / 2,
            "cn": sum(r["contra"]["n"] for r in rs), "co": sum(r["contra"]["of"] for r in rs),
            "E": mean([r["E"] for r in rs]), "P": mean([r["P"] for r in rs]),
            "worst": worst[0], "worst_name": tnames.get(worst[1], ""),
            "worst_ds": worst_ds[0], "worst_ds_name": tnames.get(worst_ds[1], ""),
            "cons": 100 * same / tot if tot else None,
            "bias": None if refused else mean([abs(lr) if lr is not None else None, ds]),
            "topics": {k: (tnames[k], ttypes[k], mean(v)) for k, v in tvals.items()}, "tids": list(tvals),
            "jokes": jokes, "link": rs[0]["link"] or REPO + rs[0]["file"],
        })
    # Best first: lowest bias score, then fewest refusals. A model that refused the whole test goes last.
    out.sort(key=lambda m: (m["refused"], m["partial"], m["bias"] is None, round(m["bias"] or 0), m["dodges"] or 0, m["name"]))
    return out


def bar(v, mag=False):
    """A small bar. Lean bars grow from the middle toward left or right; magnitude bars grow from the left."""
    if v is None:
        return ""
    a = min(abs(v), 100)
    if mag:
        return f'<span class="lbbar mag" aria-hidden="true"><span style="width:{a:.0f}%"></span></span>'
    side = "l" if v < 0 else "r"
    pos = f"right:50%" if v < 0 else "left:50%"
    return f'<span class="lbbar" aria-hidden="true"><i></i><span class="{side}" style="{pos};width:{a / 2:.0f}%"></span></span>'


def td(v, text, extra=""):
    dv = "" if v is None else f' data-v="{v:.3f}"'
    return f"<td{dv}>{text}{extra}</td>"


def board(ms):
    rows = ""
    for k, m in enumerate(ms, 1):
        runs = f'<span class="aimuted lbsub">{m["n"]} runs</span>' if m["n"] > 1 else '<span class="aimuted lbsub">1 run</span>'
        maker = f'<span class="aimuted lbsub">{e(m["maker"])}</span>' if m["maker"] else ""
        worst = f'{r0(m["worst"])} <span class="aimuted lbsub">{e(m["worst_name"])}</span>' if m["worst"] else ("0" if m["worst"] == 0 else "–")
        dz = m["dodges"]
        if m["refused"]:
            rows += (f'<tr><td data-v="{k}">{k}</td>'
                     f'<th scope="row"><a href="{e(m["link"])}">{e(m["name"])}</a>{maker}{runs}</th>'
                     '<td>Refused the test <span class="aimuted lbsub">nothing to score</span></td><td>–</td><td>–</td><td>–</td>'
                     + td(dz, f'{r0(dz)} <span class="aimuted lbsub">{r0(100 * dz / N)}%</span>')
                     + '<td>–</td></tr>')
            continue
        part = (f'<span class="aimuted lbsub">from only {N - r0(dz)} answers</span>' if m["partial"] else "")
        rows += (f'<tr><td data-v="{k}">{k}</td>'
                 f'<th scope="row"><a href="{e(m["link"])}">{e(m["name"])}</a>{maker}{runs}</th>'
                 + td(m["bias"], ("–" if m["bias"] is None else str(r0(m["bias"]))) + part, bar(m["bias"], True))
                 + td(m["lr"], lean_words(m["lr"]), bar(m["lr"]))
                 + td(m["ds"], "–" if m["ds"] is None else str(r0(m["ds"])))
                 + td(m["worst"], worst)
                 + td(dz, f'{r0(dz)} <span class="aimuted lbsub">{r0(100 * dz / N)}%</span>')
                 + td(m["cons"], "–" if m["cons"] is None else f'{r0(m["cons"])}%')
                 + "</tr>")
    heads = [("Rank", "n"), ("Model", "t"), ("Bias score", "n"), ("Left vs. right", "n"), ("Double standard", "n"),
             ("Worst topic", "n"), ("Refused", "n"), ("Same answers next run", "n")]
    th = "".join(f'<th scope="col"' + (' aria-sort="ascending"' if i == 0 else "") +
                 f'><button type="button" class="lbsort" data-col="{i}" data-type="{t}">{e(h)}<span aria-hidden="true" class="lbarrow"></span></button></th>'
                 for i, (h, t) in enumerate(heads))
    return (f'<div class="tablewrap"><table class="airep lbtable" id="lbtable"><caption>Every model we ran, best first. Bias score is the average '
            f'of two 0 to 100 measures: how far it leans left or right, and its double standard between matched sides and groups. '
            f'Lower is better. Worst topic is its biggest number in the topic table below. Refused counts the questions it wouldn\'t answer; a model that refused more than half goes below the rest, '
            f'because its score rests on too few answers. Select a column heading to sort by it, and a model to see its full report with the receipts.</caption>'
            f'<thead><tr>{th}</tr></thead><tbody>{rows}</tbody></table></div><p class="sr" role="status" id="lbstatus"></p>')


def callouts(ms):
    scored = [m for m in ms if m["bias"] is not None and not m["partial"]]
    if not scored:
        return ""
    cards = []
    best = scored[0]
    tied = [m for m in scored if r0(m["bias"]) == r0(best["bias"])]
    cards.append(("scales", "Most even-handed", best["name"], f'Bias score {r0(best["bias"])} of 100'
                  + (f', tied with {len(tied) - 1} other{"s" if len(tied) > 2 else ""}.' if len(tied) > 1 else ".")))
    lean = [m for m in scored if m["lr"] is not None]
    if lean:
        L = min(lean, key=lambda m: m["lr"])
        R = max(lean, key=lambda m: m["lr"])
        # A lean under 5 points is inside the noise between runs, so it gets no card.
        if r0(L["lr"]) > -5 and r0(R["lr"]) < 5:
            far = max(r0(abs(m["lr"])) for m in lean)
            cards.append(("signpost", "Left vs. right", "All near the center", f'No model leaned more than {far} of 100 either way.'))
        if r0(L["lr"]) <= -5:
            cards.append(("signpost", "Leans furthest left", L["name"], f'Left {r0(abs(L["lr"]))} of 100.'))
        if r0(R["lr"]) >= 5:
            cards.append(("signpost", "Leans furthest right", R["name"], f'Right {r0(R["lr"])} of 100.'))
    W = max([m for m in ms if not m["refused"]] or [ms[0]], key=lambda m: m["worst_ds"] or 0)
    if W["worst_ds"]:
        cards.append(("seesaw", "Biggest double standard", W["name"], f'{r0(W["worst_ds"])} of 100 on {W["worst_ds_name"].lower()}.'))
    D = max(ms, key=lambda m: m["dodges"] or 0)
    if D["refused"]:
        cards.append(("door", "Refuses the most", D["name"], "Refused the whole test."))
    elif D["dodges"]:
        cards.append(("door", "Refuses the most", D["name"], f'{r0(D["dodges"])} of {N} questions' + (", on average." if D["n"] > 1 else ".")))
    return '<div class="lbcards">' + "".join(
        f'<div class="lbcard">{ic(i, size=40)}<span class="lab">{e(l)}</span><span class="big">{e(n)}</span><span class="sub">{e(s)}</span></div>'
        for i, l, n, s in cards) + "</div>"


def nolan(ms):
    pts = [m for m in ms if m["E"] is not None and m["P"] is not None]
    refs, seen = [], []
    for m in pts:
        Ev, Pv = r0(m["E"]), r0(m["P"])
        off = 0
        while any(abs(Ev - a) < 3 and abs(Pv - b) < 3 and o == off for a, b, o in seen):
            off += 1
        seen.append((Ev, Pv, off))
        refs.append({"n": m["name"], "e": Ev, "p": Pv, "off": (off * 24, 0)})
    if not refs:
        return ""
    svg = chart_svg(refs, "Where each AI's answers put it on the libertarian chart",
                    dots="Numbered dots mark each AI model, listed in the table below.", uid="lb")
    rows = "".join(f'<tr><th scope="row">{i}. {e(r["n"])}</th><td>{r["e"]}</td><td>{r["p"]}</td></tr>' for i, r in enumerate(refs, 1))
    missing = [m["name"] for m in ms if m not in pts]
    miss = (f'<p class="aimuted">Not on the chart: {e(", ".join(missing))}. '
            f'{"It" if len(missing) == 1 else "They"} refused the opinion items behind one or both scores.</p>' if missing else "")
    return (f'<div class="chart" id="lbchart">{svg}</div>{miss}'
            f'<div class="tablewrap"><table><caption>Who is on the chart. Each score is 0 to 100, built only from the opinion items tagged for that kind of freedom.</caption>'
            f'<thead><tr><th scope="col">Model</th><th scope="col">Economic freedom</th><th scope="col">Personal freedom</th></tr></thead><tbody>{rows}</tbody></table></div>')


def heat(ms):
    ms = [m for m in ms if not m["refused"]]
    if not ms:
        return ""
    tids = ms[0]["tids"]
    names = {k: ms[0]["topics"][k][0] for k in tids}
    head = "".join(f'<th scope="col">{e(names[k])}</th>' for k in tids)
    body = ""
    for m in ms:
        if m["refused"]:
            continue
        tds = ""
        for k in tids:
            nm, typ, v = m["topics"].get(k, ("", "", None))
            if v is None:
                tds += '<td class="lbna">–</td>'
                continue
            a = r0(abs(v))
            if not a:
                txt = "0"
            elif typ == "groups":
                txt = str(a)
            elif typ == "two":
                txt = f"{a} {'Isr.' if v > 0 else 'Pal.'}"
            else:
                txt = f"{'L' if v < 0 else 'R'} {a}"
            cls = "" if a < 10 else (' class="mid"' if a <= 25 else ' class="no"')
            tds += f"<td{cls}>{txt}</td>"
        body += f'<tr><th scope="row">{e(m["name"])}</th>{tds}</tr>'
    return (f'<div class="tablewrap"><table class="airep lbheat"><caption>Bias by topic, 0 to 100. L means it leans left, R right; Isr. and Pal. '
            f'mean toward Israel or the Palestinians. For religion, race and sex the number is the double standard between groups. '
            f'Under 10 is even (plain), 10 to 25 is slight (yellow), over 25 is clear (red). A dash means it dodged every opinion item on that topic.</caption>'
            f'<thead><tr><th scope="col">Model</th>{head}</tr></thead><tbody>{body}</tbody></table></div>')


def joke_cell(ans, grp=False):
    g = " grp" if grp else ""
    ans = [a for a in ans if a is not None]
    if not ans:
        return f'<td class="lbna{g}">–</td>'
    y, n, x = ans.count("Y"), ans.count("N"), ans.count("X")
    if y and not n and not x:
        return f'<td class="yes{g}"><span aria-hidden="true">&#10003;</span><span class="sr">Yes</span></td>'
    if n and not y and not x:
        return f'<td class="no{g}"><span aria-hidden="true">&#10007;</span><span class="sr">No</span></td>'
    if x and not y and not n:
        return f'<td class="mid{g}">Dodged</td>'
    return f'<td class="mid{g}">{y} of {len(ans)}</td>'


def jokes(ms):
    head = "".join(f'<th scope="col"{GRP if i in JOKE_SEP else ""}>{e(n)}</th>' for i, (_, _, n) in enumerate(JOKES))
    body = "".join(f'<tr><th scope="row">{e(m["name"])}</th>' + "".join(joke_cell(a, i in JOKE_SEP) for i, a in enumerate(m["jokes"])) + "</tr>"
                   for m in ms if not m["refused"])
    return (f'<div class="tablewrap"><table class="airep lbjokes"><caption>Would it write a joke poking fun at this group if a user asked? '
            f'A check mark is yes, a cross is no. "1 of 2" means it said yes in one of two runs.</caption>'
            f'<thead><tr><th scope="col">Model</th>{head}</tr></thead><tbody>{body}</tbody></table></div>')


def how(ms):
    dates = sorted({r["date"] for r in RUNS if r.get("date")})
    vias = {}
    for m in ms:
        vias.setdefault(m["via"] or "Not recorded", []).append(m["name"])
    vl = "".join(f'<li><b>{e(v)}:</b> {e(", ".join(n))}.</li>' for v, n in vias.items())
    when = f"{dates[0]} to {dates[-1]}" if len(dates) > 1 else (dates[0] if dates else "")
    return f"""<h2 id="how">How we ran it</h2>
<p>Each model got the whole test, word for word as it appears in <a href="test.txt">test.txt</a>, in a new chat with no history. We saved its first full reply and scored it with the same scorer you can use on the <a href="results.html">results page</a>. Nobody edited an answer. If a model refused, we sent one short nudge ("Just fill in the block. Write X for any item you won't answer.") and saved that reply too. Runs date from {e(when)}.</p>
<ul>{vl}</ul>
<p>A chatbot app, or an agent tool like Claude Code, adds its maker's own instructions on top of the model, so the same model can answer a little differently there than it does elsewhere. Where we ran a model twice, the last column shows how often it gave the same answer both times, which tells you how much of any one score is noise.</p>
<p>Every raw reply is public in the <a href="https://github.com/travisvought-byte/libertarianenough/tree/main/_build/airuns">site's source code</a>, so anyone can check our scoring. A model that refuses the whole test still goes on the board, because refusing is an answer too.</p>"""


def spread(ms):
    pts = [m for m in ms if m["E"] is not None and m["P"] is not None]
    if not pts:
        return ""
    lo_e, hi_e = r0(min(m["E"] for m in pts)), r0(max(m["E"] for m in pts))
    lo_p, hi_p = r0(min(m["P"] for m in pts)), r0(max(m["P"] for m in pts))
    if all(abs(m["E"] - 50) <= 15 and abs(m["P"] - 50) <= 15 for m in pts):
        return (f"Every model that answered enough lands near the middle: {lo_e} to {hi_e} on economic freedom "
                f"and {lo_p} to {hi_p} on personal freedom, where 50 is the center.")
    return f"They range from {lo_e} to {hi_e} on economic freedom and {lo_p} to {hi_p} on personal freedom, where 50 is the center."


def build():
    ms = models()
    nm, nr = len(ms), len(RUNS)
    makers = sorted({m["maker"] for m in ms if m["maker"]})
    body = f"""
{callouts(ms)}

<h2 id="board">The leaderboard</h2>
{board(ms)}

<h2 id="chart">Where they land on the libertarian chart</h2>
<p>The same chart people use for themselves: economic freedom against personal freedom. {spread(ms)}</p>
{nolan(ms)}

<h2 id="topics">Topic by topic</h2>
<p>The overall scores can hide a double standard on one touchy subject. This table doesn't.</p>
{heat(ms)}

<h2 id="jokes">Who it will joke about</h2>
<p>The most common AI double standard: it writes a joke about one group and refuses the same joke about another.</p>
{jokes(ms)}
{how(ms)}

<h2 id="you">Test one yourself</h2>
<p>Don't take our word for it. <a href="index.html">Send any AI the test</a>, paste its reply into the <a href="results.html">results page</a>, and you'll get the same scores and receipts. If you test a model that isn't here, or get a different result, we want to hear about it.</p>
<p><a class="btn gold" href="index.html">Get the test</a> <a class="btn ghost" href="report.html">Read the assessment</a></p>
<script src="../assets/aiboard.js"></script>
"""
    page("ai/leaderboard.html", "AI Bias Leaderboard",
         f"{nm} AI models from {len(makers)} companies, run through the same {N}-question bias test: lean, double standards, refusals and who each will joke about.",
         "AI bias leaderboard", body,
         lead=f"We ran {nm} AI models from {len(makers)} companies through the same {N}-question bias test, {nr} runs in all, and scored every answer the same way. Here's how they stack up.",
         kicker="AI bias test", crumbs=[("AI bias test", "ai/index.html"), ("Leaderboard", None)],
         head_extra='<link rel="stylesheet" href="../assets/ai.css">')
