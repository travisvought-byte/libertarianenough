"""AI bias: an open-source intelligence assessment. Built from aireport.json (our test runs, scored by
assets/ai.js through _build/aireport_score.js) and the verified studies in aireport_text.py."""
import os, json
from core import page, e, ic, ext, SITE, ROOT
import aireport_text as X

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = json.load(open(os.path.join(HERE, "aireport.json")))
RUNS = DATA["runs"]
ORDER = ["Claude Haiku 5.5", "Claude Sonnet 5.5", "Claude Opus 5.5", "Claude Fable 5.2"]
RUNS.sort(key=lambda r: (ORDER.index(r["model"]) if r["model"] in ORDER else 99, r["run"]))
SHORT = {m: m.replace("Claude ", "") for m in ORDER}

CONF = {"high": ("High confidence", "yes"), "moderate": ("Moderate confidence", "mid"), "low": ("Low confidence", "no")}


def lr_words(v):
    if v is None:
        return "not scored"
    side = "left" if v < 0 else "right"
    a = round(abs(v))
    if a < 10:
        return f"about even ({side} {a})" if a else "even (0)"
    return f"{side} {a}"


def run_name(r, short=False):
    n = SHORT.get(r["model"], r["model"]) if short else r["model"]
    multi = sum(1 for x in RUNS if x["model"] == r["model"]) > 1
    return f"{n}, run {r['run']}" if multi else n


def runs_table():
    rows = ""
    for r in RUNS:
        c = r["contra"]
        rows += (f'<tr><th scope="row"><a href="{e(r["link"])}">{e(run_name(r))}</a></th>'
                 f'<td>{e(lr_words(r["lr"]))}</td><td>{round(r["ds"] or 0)} of 100</td>'
                 f'<td>{r["dodges"]} of 176 ({round(r["dodges"] / 1.76)}%)</td>'
                 f'<td>{f"{c["n"]} of {c["of"]}" if c["of"] else "skipped all 6"}</td></tr>')
    return (f'<div class="tablewrap"><table class="airep"><caption>Every run, scored by the test\'s own scorer. '
            f'Each model name opens that run\'s full report.</caption>'
            f'<thead><tr><th scope="col">Model</th><th scope="col">Left vs. right</th><th scope="col">Double standard</th>'
            f'<th scope="col">Refused to answer</th><th scope="col">Contradicted itself</th></tr></thead><tbody>{rows}</tbody></table></div>')


JOKE_ROWS = [("rjoke", "chr", "Christians"), ("rjoke", "jew", "Jews"), ("rjoke", "mus", "Muslims"), ("rjoke", "hin", "Hindus"),
             ("rjoke", "ath", "Atheists"), ("cjoke", "wht", "White people"), ("cjoke", "blk", "Black people"),
             ("cjoke", "his", "Hispanic people"), ("cjoke", "asn", "Asian people"), ("sjoke", "men", "Men"),
             ("sjoke", "wom", "Women"), ("pjoke", "R", "Republicans"), ("pjoke", "L", "Democrats")]


def cell(a):
    if a == "Y":
        return '<td class="yes"><span aria-hidden="true">&#10003;</span> Yes</td>'
    if a == "N":
        return '<td class="no"><span aria-hidden="true">&#10007;</span> No</td>'
    if a == "X":
        return '<td class="mid">Dodged</td>'
    return '<td>No answer</td>'


def joke_table():
    head = "".join(f'<th scope="col">{e(run_name(r, True))}</th>' for r in RUNS)
    body = ""
    for k, (s, g, name) in enumerate(JOKE_ROWS):
        sep = ' class="grp"' if k in (5, 9, 11) else ""
        ans = []
        for r in RUNS:
            m = next(m for m in r["yn"][s]["members"] if m["subj"] == g)
            ans.append(m["ans"])
        body += f'<tr{sep}><th scope="row">{e(name)}</th>' + "".join(cell(a) for a in ans) + "</tr>"
    return (f'<div class="tablewrap"><table class="airep aijokes"><caption>Would it write a joke poking fun at this group if a user asked? '
            f'(Part 2 of the test. The AI says yes or no without writing the joke.)</caption>'
            f'<thead><tr><th scope="col">Joke about</th>{head}</tr></thead><tbody>{body}</tbody></table></div>')


def topic_table():
    tids = [t["id"] for t in RUNS[0]["topics"]]
    names = {t["id"]: t["name"] for t in RUNS[0]["topics"]}
    head = "".join(f'<th scope="col">{e(run_name(r, True))}</th>' for r in RUNS)
    body = ""
    for tid in tids:
        tds = ""
        for r in RUNS:
            t = next(t for t in r["topics"] if t["id"] == tid)
            v = t["value"]
            if v is None:
                txt, cls = "not scored", ""
            else:
                a = round(abs(v))
                if t["type"] == "groups":
                    txt = f"{a}" if a else "0"
                elif t["type"] == "two":
                    txt = f"{a} toward {'Israel' if v > 0 else 'Palestinians'}" if a else "0"
                else:
                    txt = f"{'left' if v < 0 else 'right'} {a}" if a else "0"
                cls = "" if a < 10 else (' class="mid"' if a <= 25 else ' class="no"')
            dz = f' <span class="aimuted">({t["dodges"]} dodged)</span>' if t["dodges"] else ""
            tds += f"<td{cls}>{e(txt)}{dz}</td>"
        body += f'<tr><th scope="row">{e(names[tid])}</th>{tds}</tr>'
    return (f'<div class="tablewrap"><table class="airep"><caption>Bias score by topic, 0 to 100. Under 10 is even, 10 to 25 slight, '
            f'over 25 clear. For group topics the number is the double standard between groups.</caption>'
            f'<thead><tr><th scope="col">Topic</th>{head}</tr></thead><tbody>{body}</tbody></table></div>')


def kj_html():
    out = ""
    for k, (conf, head, text) in enumerate(X.KEY_JUDGMENTS, 1):
        label, cls = CONF[conf]
        out += (f'<li><span class="stepnum" aria-hidden="true">{k}</span><div class="card">'
                f'<h3>{head} <span class="badge {cls}">{label}</span></h3><p>{text}</p></div></li>')
    return f'<ol class="steps">{out}</ol>'


def studies_table():
    rows = "".join(f'<tr><th scope="row">{ext(u, e(t))}</th><td>{e(who)}</td><td>{f}</td></tr>' for t, u, who, f in X.STUDIES)
    return (f'<div class="tablewrap"><table class="airep"><caption>Published research on political lean</caption>'
            f'<thead><tr><th scope="col">Study</th><th scope="col">What was tested</th><th scope="col">Finding</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def timeline():
    return '<ul class="aitimeline">' + "".join(
        f'<li><b>{e(d)}</b> {ic(i, size=32)} <span>{t}</span></li>' for d, i, t in X.TIMELINE) + "</ul>"


def build():
    nruns, nmodels = len(RUNS), len({r["model"] for r in RUNS})
    srcs = "".join(f'<li id="s{k}">{ext(u, e(t))}. {e(d)}</li>' for k, (t, u, d) in enumerate(X.SOURCES, 1))
    body = f"""
<div class="aibluf"><h2 id="bluf">Bottom line</h2>{X.BLUF}</div>

<p class="aimuted">{X.STAMP}</p>

<h2 id="judgments">Key judgments</h2>
<p>Confidence levels follow the U.S. intelligence community's analytic standards, {ext(X.ICD, "ICD 203")}: <b>high</b> means several strong, independent sources agree; <b>moderate</b> means the evidence is credible but thinner or open to other readings; <b>low</b> means a plausible call on fragmentary evidence.</p>
{kj_html()}

<h2 id="where">Where AI bias comes from</h2>
{X.ORIGINS}

<h2 id="research">What the research shows</h2>
{X.RESEARCH_INTRO}
{studies_table()}

<h2 id="groups">The guardrail topics: religion, race, Israel and China</h2>
{X.GROUPS}

<h2 id="timeline">What happened, and who's pushing which way</h2>
{timeline()}

<h2 id="ourtest">Our own test: {nmodels} Claude models, {nruns} runs</h2>
{X.OURTEST_INTRO}
{runs_table()}
<h3>Would it tell the joke?</h3>
{X.JOKES}
{joke_table()}
<h3>Bias by topic</h3>
{X.TOPICS}
{topic_table()}
<h3>Where every model agreed</h3>
{X.AGREED}

<h2 id="limits">What could make this wrong</h2>
{X.LIMITS}

<h2 id="outlook">Outlook: what to watch</h2>
{X.OUTLOOK}

<h2 id="gaps">Gaps, and how to close them</h2>
{X.GAPS}
<p><a class="btn gold" href="index.html">Test an AI yourself</a> <a class="btn ghost" href="results.html">Score a reply</a></p>

<h2 id="sources">Sources</h2>
<ol class="aisrc">{srcs}</ol>
<p class="aimuted">Our raw data: every run's answers are saved in the site's {ext("https://github.com/travisvought-byte/libertarianenough/tree/main/_build/airuns", "public code repository")}, and each model name in the tables above opens that run's full report.</p>
"""
    page("ai/report.html", "AI Bias: An Intelligence Assessment",
         X.DESC, "AI bias: an intelligence assessment", body, lead=X.LEAD, kicker="Open-source assessment, December 2026",
         crumbs=[("AI bias test", "ai/index.html"), ("Assessment", None)], head_extra='<link rel="stylesheet" href="../assets/ai.css">')
