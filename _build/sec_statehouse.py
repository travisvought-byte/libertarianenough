"""Statehouse, the governing simulator: statehouse/index.html. The game is assets/statehouse.js; its content and
state data are statehousedata.py (exported to assets/statehouse-data.js)."""
from core import page, e, ic, ext
import statehousedata as G
import statehouseagenda as AG


COMPARE = [
    ("Democracy 4", "https://positech.co.uk/democracy4",
     "Paid, national and fictional. Its web of voter groups reacting to policies is the classic of the genre."),
    ("Counties Work (iCivics)", "https://ed.icivics.org/games/counties-work",
     "Free and built for classrooms: run a county and answer residents' requests. No real data, and choices don't echo later."),
    ("Florida TaxWatch Budget Game", "https://www.floridataxwatch.org/programs/budget-game/",
     "Real state numbers, but one round of balancing a budget, with no voters and no politics."),
    ("UNC School of Government budget simulation", "https://www.sog.unc.edu/resources/tools/budget-simulation",
     "A local government budget exercise for officials. Realistic, and not a game about winning people over."),
    ("Government Simulator (Steam)", "https://store.steampowered.com/app/731920/Government_Simulator/",
     "Paid, national and fictional, with deep policy sliders."),
]


def blocs_table():
    rows = "".join(
        f'<tr><th scope="row">{e(b["name"])}</th><td>{e(b["about"])}</td><td>{e(b["punish"])}</td></tr>' for b in G.BLOCS)
    return ('<div class="tablewrap"><table class="sh-tbl"><caption>The eight voting groups</caption><thead><tr>'
            '<th scope="col">Group</th><th scope="col">Who they are</th><th scope="col">What they punish</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def projects_list():
    return "".join(
        f'<div class="card">{ic(p["icon"])}<h3>{e(p["name"])}</h3><p><b>Now:</b> {e(p["now"])}</p><p><b>The fix:</b> {e(p["fix"])}</p></div>'
        for p in G.PROJECTS.values())


def agenda_list():
    out = []
    for cid, name, icon in AG.CATS:
        items = [a for a in AG.AGENDA.values() if a["cat"] == cid]
        if items:
            names = "; ".join(e(a["ti"].replace("{S}", "the state")) for a in items)
            out.append(f'<div class="card">{ic(icon)}<h3>{e(name)}</h3><p>{names}.</p></div>')
    return "".join(out)


def data_table():
    out = []
    for name, rows in G.data_sources():
        items = ""
        for r in rows:
            label = ext(r["url"], e(r["label"])) if r["url"] else e(r["label"])
            when = f' <span class="sm">({e(r["when"])})</span>' if r["when"] else ""
            items += f"<li>{label}{when}</li>"
        out.append(f'<h3>{e(name)}</h3><ul>{items}</ul>')
    return "".join(out)


def research_list():
    src = G.sources()
    items = sorted(src.values(), key=lambda s: s["t"].lower())
    return "<ul>" + "".join(f'<li>{ext(s["u"], e(s["t"]))}: {e(s["f"])}</li>' for s in items) + "</ul>"


def build():
    n = len(G.CARDS)
    na = len(AG.AGENDA)
    body = f"""
<h2 class="sr" id="play">Play the game</h2>
<div class="sh" id="statehouse">
<noscript><p class="warn">Statehouse needs JavaScript to run. How it works and every source it uses are written out below, and the rest of the site works without it.</p></noscript>
</div>

<h2 id="how">How to play</h2>
<ol class="steps">
<li><span class="stepnum">1</span><div class="card"><h3>Pick a real state and a party</h3><p>Each state starts with its real population, economy, budget, legislature and voting history. Your party decides who likes you on day one and how many votes you start with.</p></div></li>
<li><span class="stepnum">2</span><div class="card"><h3>Make one big decision a season</h3><p>Budgets, a minimum wage push, a stadium deal, a teachers' strike, a storm. Before you choose, every option shows who it moves: each group's size in voters, how many of them it wins or loses, and the net. It also shows the vote count it would get and what tends to follow.</p></div></li>
<li><span class="stepnum">3</span><div class="card"><h3>Push your own agenda</h3><p>{na} proposals of your own, from sunset reviews and an independent map commission to right to repair and permitless carry. The legislature takes up one a season, so a term has room for {G.TURNS} at most. Pick the route too: a bill, a bill with a sunset clause, an executive order, a citizen ballot measure, or a constitutional amendment.</p></div></li>
<li><span class="stepnum">4</span><div class="card"><h3>Spend your {G.DAYS} days</h3><p>Show up for a group, work the legislature, raise money, run ads, or fix one broken system all the way through. Each choice pays differently over time.</p></div></li>
<li><span class="stepnum">5</span><div class="card"><h3>Live with what follows</h3><p>Second- and third-order effects arrive seasons later. Angry groups protest, petition to repeal your laws, or recall you, using the rules your state really has.</p></div></li>
<li><span class="stepnum">6</span><div class="card"><h3>Face the voters</h3><p>Four years, {G.TURNS} seasons. Be above 50% approval at the end and you're re-elected.</p></div></li>
</ol>
<p class="sm">Your term is saved in this browser only.</p>

<h2 id="chance">Nothing is left to chance</h2>
<p>There are no dice in Statehouse. The same state, the same party and the same choices always give the same result. How each group reacts comes from who lives in the state: how many people rent, how many are over 65, how many belong to a union, how they voted in 2024. A minimum wage hike lands differently in Mississippi than in Washington because the wages are different, not because of luck.</p>
<p>So the game rewards what wins real campaigns: knowing who you govern, counting votes before you call them, spending time where it compounds, and finishing what you start. Play it carelessly and you'll lose in any state. Play it with a plan and you can win in most of them, even as the party the state usually votes against.</p>

<h2 id="teaches">What it teaches</h2>
<p>The lessons come from <a href="../book.html">The Asymmetric Libertarian</a>, where they fit. The game shows them instead of preaching them.</p>
<div class="grid">
<div class="card">{ic("clock")}<h3>Money spikes. Time compounds.</h3><p>Ads give a quick bump that's mostly gone by next season. Showing up for a group builds trust that keeps growing.</p></div>
<div class="card">{ic("layers")}<h3>Fix one system completely</h3><p>Map it, pass it, build it, lock it in. A fix that's only passed changes nothing. "Pick one system. Fix it completely. Make it visible. Prove change is possible. Then repeat."</p></div>
<div class="card">{ic("signpost")}<h3>Show what works now</h3><p>"Don't tell me what you passed. Tell me what works now." Showing results answers the four questions people really ask: how long, how much, what if I mess up, can I figure it out.</p></div>
<div class="card">{ic("key")}<h3>If it can quietly go back, it will</h3><p>A fix you never lock in fades as agencies drift back to the old steps. Locked in, it stays.</p></div>
<div class="card">{ic("road")}<h3>Second and third acts</h3><p>Rent caps shrink the rental supply years later. Gimmick budgets come due for the next governor. Every effect is tied to published research, linked on the card and below.</p></div>
<div class="card">{ic("seesaw")}<h3>Count the voters, not the votes</h3><p>A bill can pass the legislature and still cost you more people than it wins. Some choices are close calls; some please a few thousand people and anger a few hundred thousand. The numbers are on the card before you choose.</p></div>
<div class="card">{ic("gavel")}<h3>The route matters</h3><p>An executive order needs no vote but does less and can be undone. A sunset clause wins over fence-sitters. Going straight to the voters skips the legislature, and lawmakers remember it. Changing the rules themselves, like who draws the maps, changes every vote after.</p></div>
<div class="card">{ic("people")}<h3>Govern the state you have</h3><p>Groups punish different things. A plan that works in a city-heavy state can sink you in a rural one, and the numbers on screen tell you which before you choose.</p></div>
</div>

<h2 id="fixes">Five systems you can fix</h2>
<p>Each is a common way a state government makes ordinary life harder than it needs to be. The first fix you finish teaches your team the method, so every other fix starts already mapped.</p>
<div class="grid">{projects_list()}</div>

<h2 id="agenda">The agenda</h2>
<p>Each state gets the proposals that make sense there: no voter ID bill where the state already has one, no liquor privatization where the state never sold liquor. Every proposal shows its research, and the lists of which states already have what come from the sources below.</p>
<div class="grid">{agenda_list()}</div>

<h2 id="people">The people</h2>
<p>Every state has the same eight groups in different sizes, set from its own data. A group's size is its share of the people who voted for president in that state in 2024, and when a group's mood moves 1 point, about 1% of it changes its mind about you. The shares come from public data: rural voters from the urban population share, suburban homeowners and city renters from homeownership, seniors from the share over 65, union households from union membership, and working families from the poverty rate. Business owners and liberty voters are smaller and steadier. Starting moods follow your party and how the state voted in 2024, then are set so you begin near half the state, since you just won.</p>
{blocs_table()}

<h2 id="compare">How it compares</h2>
<p>We looked for a game like this before building one. Good ones exist, but none is free, set in a real US state with real data, and built around consequences that play out over a term.</p>
<ul>{"".join(f"<li>{ext(u, e(t))}: {e(d)}</li>" for t, u, d in COMPARE)}<li>Suzerain: a story-driven game about ruling a fictional country.</li></ul>

<h2 id="data">Where the numbers come from</h2>
<p>Each state's facts come from public sources, with the date of each:</p>
{data_table()}
<h3>The research behind the {n} decisions and {na} proposals</h3>
<p>Every effect in the game points to one of these. Where research is mixed, the game says so and keeps the effect small.</p>
{research_list()}

<p>More practice: <a href="../rpg/index.html">Herding Porcupines</a> is about building a coalition for one local measure, and <a href="../life/index.html">What would you actually do?</a> asks how you'd handle real choices yourself. For the real thing, read <a href="../plan/index.html">the plan</a>.</p>
"""
    page("statehouse/index.html", "Statehouse: the governing simulator",
         "A free game: govern a real US state for four years. Real population and budget data, voters who push back, and second- and third-order effects tied to published research.",
         "Statehouse", body, kicker="The governing simulator",
         lead="Govern a real state for one term. Every group remembers, every choice has a second act, and nothing is left to chance.",
         crumbs=[("Statehouse", "")], scripts=("assets/statehouse-data.js", "assets/statehouse.js"), wide=True)
