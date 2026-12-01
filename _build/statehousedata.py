"""Statehouse, the governing simulator: statehouse/index.html. The game is assets/statehouse.js.

Everything here is exported to assets/statehouse-data.js by build.py. State numbers come from the
JSON files in data/statehouse/ (each field carries its own source URL and date). Research behind
the cards is data/statehouse/sources.json (35 claims, each checked against the page it cites).
"""
import json, os
import statehouseagenda as AG

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DD = os.path.join(ROOT, "data", "statehouse")


def _load(name):
    with open(os.path.join(DD, name), encoding="utf-8") as f:
        return json.load(f)


DEMO = _load("demographics.json")
POL = _load("politics.json")
ECO = _load("economy.json")
RES = _load("sources.json")
with open(os.path.join(ROOT, "data", "cannabis-status.json"), encoding="utf-8") as f:
    CAN = json.load(f)

TURNS = 16      # 4 years x 4 seasons
DAYS = 3        # days on the calendar each season

# ---------------------------------------------------------------- research sources
# key -> (number in sources.json, short label for the game, one line in our own words)
SRCMAP = {
    "cbo_mw": (1, "CBO, 2019", "A $15 federal minimum: higher pay for 17 million workers; a median estimate of 1.3 million fewer jobs."),
    "cengiz": (2, "Cengiz, Dube, Lindner and Zipperer, 2019", "138 state increases: low-wage job counts held steady over five years."),
    "rentctl": (3, "Diamond, McQuade and Qian, 2019", "San Francisco: tenants stayed put, but landlords cut rental supply 15% and citywide rents rose 5.1%."),
    "oregon": (4, "NLIHC on Oregon SB 608, 2019", "First statewide rent cap: 7% plus inflation, tightened in 2023 to a 10% ceiling."),
    "foxconn": (5, "PBS Wisconsin, 2021", "Foxconn: $2.85 billion promised for 13,000 jobs, cut to $80 million for 1,454."),
    "bartik": (6, "Bartik, Upjohn Institute, 2018", "Incentives tip only 2 to 25% of firms; most would have come anyway."),
    "stadium": (7, "Bradbury, Coates and Humphreys, 2023", "130+ studies: very limited economic impact from stadiums."),
    "kansas": (8, "Gale, Brookings, 2017", "Kansas 2012 tax cuts: growth lagged neighbors; a Republican legislature reversed them in 2017."),
    "wa_cg": (9, "Washington Dept. of Revenue, 2023", "Washington's 7% capital gains tax, upheld by the state Supreme Court in 2023 (9.9% tier added 2025)."),
    "medicaid": (10, "KFF, 2023", "Expansion: Washington pays 90%; hospital finances improved, rural hospitals most."),
    "forfeit": (11, "Institute for Justice, Policing for Profit, 2026", "$82 billion forfeited since 2000; New Mexico ended civil forfeiture in 2015."),
    "colorado": (12, "Colorado General Assembly, SB20-217", "Colorado 2020: body cameras required, qualified immunity no defense in state court."),
    "bodycam": (13, "Lum, Koper, Wilson et al., Campbell review, 2020", "30 studies: about 17% fewer complaints, no clear drop in use of force."),
    "az_esa": (14, "Arizona JLBC fiscal note, 2022", "Universal ESAs: projected $33 million, cost $587 million the first year; 71% of users hadn't been in public school."),
    "wv_strike": (15, "PBS NewsHour, 2018", "West Virginia's nine-day teachers' strike ended with a 5% raise for all state workers."),
    "pension": (16, "Pew, 2026", "State pensions are still over $1 trillion short."),
    "roads": (17, "National Park Service; FHWA", "Deferred pavement upkeep costs several times more later."),
    "gouging": (18, "Giberson, Cato Regulation, 2011", "Price-gouging laws discourage outside suppliers; newer work finds them rarely enforced."),
    "opioid": (19, "KFF Health News, 2023", "$50 billion+ in settlements; at least 85% meant for treatment and prevention."),
    "datacenter": (20, "POWER Magazine on PUCO, 2025", "Ohio made big data centers pay for 85% of the power they reserve."),
    "grantspass": (21, "SCOTUSblog, 2024", "Grants Pass v. Johnson: camping bans are constitutional (6-3)."),
    "texas": (22, "CSG Justice Center", "Texas 2007: treatment and diversion instead of new prisons; $1.6 billion+ saved, 16 prisons closed."),
    "con": (23, "Mercatus Center, 2017", "Certificate-of-need states have about 30% fewer hospitals per person."),
    "sb5": (24, "Ballotpedia", "Ohio voters repealed the union law SB 5 in 2011, 62% to 38%."),
    "mi_rtw": (25, "SHRM, 2023", "Michigan repealed right-to-work in 2023, the first state in almost 60 years."),
    "prop13": (26, "California Legislative Analyst's Office, 2016", "After Prop 13, yearly home sales fell from 16% of properties to 5%."),
    "tnpromise": (27, "Schoonover et al., NBER, 2026", "Tennessee Promise: college enrollment up 5.4 points; likely pays for itself."),
    "bags": (28, "Taylor, 2019", "California's bag bans: 30% of the plastic came back as thicker trash bags."),
    "foodtruck": (29, "Institute for Justice, 2019", "Chicago's 200-foot food-truck ban was upheld in 2019."),
    "az_lic": (30, "Institute for Justice, 2019", "Arizona 2019: first state to recognize out-of-state work licenses."),
    "cleanslate": (31, "Clean Slate Initiative, 2026", "13 states and DC clear old records automatically; only 6.5% of eligible people ever apply on their own."),
    "grocery": (32, "Tax Foundation", "Grocery taxes hit the poor hardest, but blanket exemptions are poorly targeted."),
    "migration": (33, "Young, Varner et al., 2016", "Millionaires move less than everyone else; taxes play a small role."),
    "erpo": (34, "RAND, 2026", "Red-flag laws: limited evidence on suicide; inconclusive on mass shootings."),
    "can_ballot": (35, "Ballotpedia", "13 states legalized cannabis by citizen initiative, including Ohio in 2023."),
    "sunset": (36, "Texas Sunset Advisory Commission, 2025", "Since 1977: 42 agencies and programs abolished; $1.1 billion saved since 1985, $17 back for each $1 spent."),
    "regcut": (37, "Ballotpedia on Idaho, 2019", "Idaho let its whole rule book lapse in 2019; the governor's office said 75% of rules were cut or simplified and 1,804 pages removed."),
    "rainy": (38, "Pew, 2017", "Pew urges tying rainy-day deposits to revenue swings; 20 states did by 2017. A recommended practice, not a measured result."),
    "audit": (39, "Virginia JLARC, 2025", "Virginia's legislative auditors estimate their reviews have saved $1.56 billion since 1975."),
    "incentives": (40, "Pew, 2019", "About 30 states required regular reviews of tax breaks by early 2019, nearly two-thirds by December."),
    "redistrict": (41, "Ballotpedia", "Michigan voters created a citizens' map commission in 2018 (61%); Ohio voters turned one down in 2024 (54% no)."),
    "emergency": (42, "NCSL, 2023", "At least 24 states changed emergency powers in 2021; Ohio's SB 22 lets lawmakers end health orders."),
    "ethics": (43, "U.S. Department of Justice, 2023", "Ohio's former House speaker got 20 years for a racketeering scheme built on nearly $61 million in utility money."),
    "opencheck": (44, "U.S. PIRG, 2015", "OhioCheckbook took Ohio from 46th to 1st in PIRG's spending-transparency ranking."),
    "ballotrules": (45, "Ballotpedia, 2023", "Ohio voters rejected a 60% threshold for citizen amendments in August 2023, 57% to 43%."),
    "compacts": (46, "NCSBN, 2025; IMLC Commission, 2026", "43 jurisdictions are in the nurse licensure compact and 44 in the doctors' compact."),
    "voterid": (47, "Cantoni and Pons, Quarterly Journal of Economics, 2021", "Strict ID laws had no measurable effect on registration or turnout, for any group, from 2008 to 2018."),
    "autoreg": (48, "Ballotpedia, 2025", "24 states and DC register voters automatically; Oregon was first in 2015."),
    "rcv": (49, "Ballotpedia, 2024", "Alaska adopted top-four primaries and ranked-choice voting with 50.55%; a 2024 repeal failed by 743 votes."),
    "noncompete": (50, "Proskauer, 2026; Minnesota Statutes", "Minnesota voided noncompetes in 2023, joining California, North Dakota and Oklahoma; Washington followed in 2026."),
    "sportsbet": (51, "CBS Sports, 2026", "39 states and DC allow sports betting; 11 still don't."),
    "sportsbet_harm": (52, "Baker et al., NBER, 2024", "Where online betting became legal, households invested about 14% less and overdrew their accounts more."),
    "gigwork": (53, "Ballotpedia, 2020", "California's Prop 22 kept app drivers as contractors, 58.6% to 41.4%, after a $205 million campaign."),
    "liquor": (54, "Kerr, Williams and Greenfield, Alcohol and Alcoholism, 2015", "After Washington privatized liquor in 2012, stores selling spirits went from under 500 to about 1,600, and prices rose about 15%."),
    "repair": (55, "Colorado General Assembly, 2023", "Colorado was the first state to require farm equipment makers to sell parts, tools and manuals to owners."),
    "gasholiday": (56, "Jo and Klopack, 2025", "Most of the 2022 gas-tax holidays reached drivers (56 to 83%), except New York (about 3%)."),
    "eitc": (57, "ITEP, 2026", "32 states and DC have their own earned income tax credit."),
    "ak_pension": (58, "Alaska Beacon, 2026", "Alaska ended pensions for new hires in 2006; in 2026 lawmakers voted to bring them back, and the veto stood."),
    "homestead": (59, "UIC for Cook County, 2023", "Cook County's homeowner and senior exemptions shift about $1.6 billion a year onto everyone else."),
    "teacherpay": (60, "NEA, 2026; Nguyen, Anglum and Crouch, AERA Open, 2023", "Average teacher pay is $74,495; raises from school finance reforms cut turnover, slowly."),
    "adu": (61, "California HCD, 2026", "California's backyard-home permits went from 1,336 in 2016 to 30,354 in 2024, a quarter of all new homes."),
    "airbnb": (62, "Barron, Kung and Proserpio, Marketing Science, 2021", "1% more Airbnb listings raise rents about 0.018% and home prices 0.026% in a typical zip code."),
    "npscope": (63, "AANP, 2026", "27 states and DC let nurse practitioners practice without a doctor's sign-off."),
    "insulin": (64, "American Diabetes Association; HHS", "29 states and DC cap insulin copays; Medicare's $35 cap began in 2023."),
    "contraception": (65, "KFF, 2026", "36 states and DC let pharmacists prescribe birth control."),
    "con_states": (66, "NCSL via Becker's Hospital Review", "35 states and DC require a certificate of need to build or expand; 12 have repealed theirs."),
    "bail": (67, "New Jersey Judiciary, 2019", "New Jersey's pretrial jail population fell 44% in three years; new charges on release rose about a point."),
    "decrim": (68, "Ballotpedia News, 2024", "Oregon decriminalized drug possession in 2020 (58%) and made it a crime again in 2024."),
    "permitless": (69, "Giffords Law Center, 2026", "29 states allow concealed carry without a permit."),
    "permitless_evidence": (70, "RAND, 2026", "Supportive evidence that shall-issue and permitless carry laws raise violent crime and homicide."),
    "speedcam": (71, "IIHS, 2026", "Moving speed cameras cut serious and fatal crashes 39% in Montgomery County, Maryland."),
    "reading": (72, "NCES (NAEP), 2019; Mississippi First, 2025", "Mississippi's fourth-grade reading went from 12 points below the nation in 2013 to 5 above in 2024."),
    "phones": (73, "Education Week, 2026", "At least 40 states and DC now ban or limit phones in school."),
    "phones_study": (74, "Goodyear et al., Lancet Regional Health, 2025", "1,227 English students: school phone bans alone showed no difference in wellbeing, sleep or grades."),
    "openenroll": (75, "Reason Foundation, 2026", "16 states have strong open-enrollment laws; over 1.6 million students use open enrollment."),
    "rps": (76, "Greenstone and Nath, EPIC working paper, 2019", "Retail power prices were 11% higher seven years after a clean-energy mandate and 17% higher after twelve."),
    "filmcredit": (78, "Georgia Department of Audits and Accounts, 2020", "Georgia's film credit returned 10 cents in state taxes per dollar of credit (21 cents counting local taxes)."),
    "nuclear": (77, "Nuclear Energy Institute, 2026", "10 states still ban or restrict new nuclear plants; Illinois and New Jersey lifted theirs in 2026."),
}


def sources():
    out = {}
    for k, (n, label, line) in SRCMAP.items():
        r = RES[str(n)]
        out[k] = {"t": label, "u": r["url"], "f": line}
    return out


# ---------------------------------------------------------------- voting blocs
# w: how much each bloc cares about tax, jobs, cost of living, services, safety, liberty, budget.
# lean: + leans Republican, - leans Democratic. Sizes come from each state's data (see shares()).
BLOCS = [
    {"id": "rural", "name": "Small-town and rural", "icon": "fence", "lean": 0.6,
     "w": {"tax": 2, "jobs": 2, "free": 2, "serv": 1, "cost": 1},
     "about": "Farms, small towns, long drives. Suspicious of the capital.",
     "punish": "New taxes, gun rules, anything that feels dictated from the city."},
    {"id": "suburb", "name": "Suburban homeowners", "icon": "key", "lean": 0.1,
     "w": {"tax": 2, "serv": 3, "safe": 2, "cost": 1},
     "about": "Mortgages, school districts, property taxes. The swing vote.",
     "punish": "Property tax jumps, worse schools, crime, change on their street."},
    {"id": "city", "name": "City renters", "icon": "browser", "lean": -0.5,
     "w": {"cost": 3, "free": 2, "jobs": 2, "serv": 1},
     "about": "Younger, rent-burdened, online, impatient.",
     "punish": "Rent, policing they don't trust, being ignored."},
    {"id": "seniors", "name": "Seniors", "icon": "clock", "lean": 0.2,
     "w": {"tax": 2, "serv": 3, "safe": 2, "cost": 1, "budget": 1},
     "about": "Fixed incomes, Medicare, property taxes. They always vote.",
     "punish": "Utility bills, property taxes, anything near their benefits."},
    {"id": "business", "name": "Business owners", "icon": "coins", "lean": 0.4,
     "w": {"tax": 3, "free": 2, "jobs": 2, "budget": 1},
     "about": "From the corner shop to the chamber of commerce.",
     "punish": "Taxes, mandates, paperwork, surprises."},
    {"id": "unions", "name": "Union households", "icon": "handshake", "lean": -0.4,
     "w": {"jobs": 2, "serv": 3, "cost": 1},
     "about": "Teachers, trades, public workers, plants. Organized and loud.",
     "punish": "Right-to-work, pension cuts, wage freezes."},
    {"id": "families", "name": "Working families", "icon": "heart", "lean": -0.2,
     "w": {"cost": 3, "jobs": 3, "serv": 2},
     "about": "Paycheck to paycheck, kids, two jobs.",
     "punish": "Prices, lost hours, cuts to help they count on."},
    {"id": "liberty", "name": "Liberty voters", "icon": "porcupine", "lean": 0.0,
     "w": {"free": 3, "tax": 2, "budget": 2},
     "about": "Small, principled and allergic to being told what to do.",
     "punish": "New rules, new taxes, spending, surveillance."},
]

# ---------------------------------------------------------------- systems to fix (The Asymmetric Libertarian, ch. 10-13)
PROJECTS = {
    "permit": {"name": "Permitting", "icon": "stamp",
               "now": "A building permit means a dozen offices, no deadline and no way to see where it's stuck.",
               "fix": "One checklist, posted fees, a 30-day clock, and automatic approval if the state misses it.",
               "pass_b": {"business": 3, "suburb": -1},
               "fx": {"un": -0.12, "inc": 0.8, "cost": -0.6, "free": 2},
               "help": ["business", "suburb", "families"],
               "q4": ["Weeks, not months, and approval is automatic after the deadline.",
                      "One fee, posted online before you start.",
                      "Fix the problem and resubmit without starting over.",
                      "One checklist, one office."],
               "book": "Clear timelines. Automatic approval after the deadline. Fewer steps."},
    "biz": {"name": "Starting a business", "icon": "door",
            "now": "Opening a shop means separate filings with three agencies, in the right order, mostly on paper.",
            "fix": "One online registration that covers every state filing, done in a day.",
            "pass_b": {"business": 2},
            "fx": {"un": -0.08, "inc": 0.5, "free": 2},
            "help": ["business", "families", "city"],
            "q4": ["One day.", "One fee, shown up front.", "Mistakes get flagged on screen, not mailed back weeks later.",
                   "One form, one site."],
            "book": "One-step online registration."},
    "homes": {"name": "Homes by right", "icon": "key",
              "now": "Duplexes and small apartments need a zoning variance and a hearing almost everywhere.",
              "fix": "Homes that meet the code get approved by right: no hearing, no veto by the loudest neighbor.",
              "pass_b": {"suburb": -3, "city": 2},
              "fx": {"cost": -1.2, "free": 2}, "sc": {"cost": "rent"},
              "help": ["city", "families"],
              "q4": ["Approval in weeks.", "No lawyer needed for a variance.", "Revise the plans and resubmit.",
                     "If it meets the code, it's approved."],
              "book": "Allow homes by right."},
    "lic": {"name": "Work licenses", "icon": "scroll",
            "now": "A nurse, barber or electrician who moves here has to start the license over.",
            "fix": "Universal recognition: a license in good standing elsewhere works here, and simple trades need none.",
            "pass_b": {"unions": -2, "liberty": 2},
            "fx": {"un": -0.06, "inc": 0.3, "free": 2},
            "help": ["families", "liberty", "business"],
            "q4": ["Work the week you arrive.", "One transfer fee.", "A bad record still disqualifies, so the risk stays low.",
                   "Show the old license; that's the form."],
            "book": "Arizona did it first in 2019."},
    "slate": {"name": "Clean slate", "icon": "halo",
              "now": "Clearing an old record takes a lawyer and a petition, so almost nobody does it.",
              "fix": "Old records for people who stayed out of trouble get sealed automatically.",
              "pass_b": {"suburb": -1, "liberty": 2},
              "fx": {"un": -0.05, "inc": 0.3, "free": 1, "safe": -0.3},
              "help": ["families", "city", "liberty"],
              "q4": ["Automatic after the waiting period.", "Free.", "A new offense ends eligibility; nothing else does.",
                     "There's nothing to figure out. It just happens."],
              "book": "Only 6.5% of eligible people ever apply on their own."},
}


# ---------------------------------------------------------------- card helpers
def O(l, how, s, fx=None, b=None, side=None, sc=None, bs=None, rip=None, src=None, adv=None, then=None, court=False, iff=None):
    o = {"l": l, "how": how, "s": s}
    for k, v in (("fx", fx), ("b", b), ("side", side), ("sc", sc), ("bs", bs), ("rip", rip), ("src", src),
                 ("adv", adv), ("then", then), ("if", iff)):
        if v:
            o[k] = v
    if court:
        o["court"] = 1
    return o


def R(t, o, h, x, fx=None, b=None, sc=None, bs=None, card=None, iff=None, src=None):
    r = {"t": t, "o": o, "h": h, "x": x}
    for k, v in (("fx", fx), ("b", b), ("sc", sc), ("bs", bs), ("card", card), ("if", iff), ("src", src)):
        if v:
            r[k] = v
    return r


# ---------------------------------------------------------------- decision cards
# fx keys: un (unemployment, pts), inc (household income, %), cost (cost of living index), tax (tax burden
# index), serv (public services index), safe (crime index, lower is better), free (liberty score),
# rb (yearly budget balance, % of the general fund), fund (rainy-day fund, $ millions).
# sc scales an effect by a state factor; bs scales a group's reaction the same way (see factors()).
CARDS = {}


def card(cid, title, icon, cat, text, opts, when=None):
    CARDS[cid] = {"id": cid, "ti": title, "ic": icon, "cat": cat, "tx": text, "o": opts}
    if when:
        WHEN[cid] = when


WHEN = {}

card("budget", "Year {yr} budget", "dollar", "budget",
     "The general fund is {gf} a year. Your budget office says the books are roughly balanced. The legislature wants your plan.",
     [O("Steady as she goes", "budget", "Same budget, adjusted for inflation.", fx={"rb": 0.3}),
      O("Trim 3% and bank it", "budget", "Small cuts across agencies; the savings go to the rainy-day fund.",
        fx={"rb": 1.5, "serv": -1.5}, b={"unions": -3, "families": -2, "liberty": 3, "business": 1}),
      O("Invest: schools, roads, health", "budget", "Spend more where people notice.",
        fx={"rb": -1.2, "serv": 2.5}, b={"unions": 3, "families": 3, "suburb": 1, "liberty": -5, "business": -3}),
      O("Cut taxes", "budget", "Lower rates across the board.",
        fx={"tax": -2.5, "rb": -1.2}, b={"business": 3, "suburb": 2, "liberty": 3, "unions": -4, "families": -2, "seniors": -1})])

card("budget_bad", "Year {yr} budget: a hole", "dollar", "budget",
     "The budget office says spending is running ahead of revenue. The state constitution says you have to balance it. Something has to give.",
     [O("Cut spending to close it", "budget", "Agencies, aid to local governments and programs all shrink.",
        fx={"rb": 2.5, "serv": -3}, b={"unions": -6, "families": -4, "seniors": -2, "liberty": 3, "business": 1},
        rip=[R(4, 2, "Local governments pass the cuts down", "Counties and school districts raise their own levies to cover lost state aid.",
               fx={"tax": 0.8}, b={"suburb": -2})]),
      O("Raise taxes to close it", "budget", "A temporary income and sales tax bump.",
        fx={"rb": 2.5, "tax": 3.5}, b={"business": -5, "suburb": -3, "liberty": -5, "rural": -2}),
      O("Split it: half cuts, half taxes", "budget", "Everybody gives a little, so everybody's a little mad.",
        fx={"rb": 2.5, "serv": -1.5, "tax": 1.75}, b={"unions": -3, "business": -2, "liberty": -2, "families": -2}),
      O("Gimmicks: delay payments, raid funds", "budget", "Push pension payments to next year and sweep dedicated funds. Balanced on paper.",
        fx={"rb": 2.5}, b={"liberty": -2},
        rip=[R(4, 2, "The delayed bills come due", "Gimmicks move a deficit; they don't close it. Next year starts deeper in the hole.",
               fx={"rb": -3.5}),
             R(6, 3, "Ratings agencies downgrade {S}", "A lower credit rating means the state pays more to borrow for years.",
               fx={"rb": -0.4}, b={"business": -2}, src=["pension"])])])

card("quiet", "A quiet season", "compass", "gov",
     "Nothing is on fire. The press is bored. What do you do with a quiet season?",
     [O("Tour the state", "none", "Diners, county fairs, factory floors.", b={"rural": 2, "seniors": 1, "families": 1}),
      O("Clean house at an agency", "order", "Cut an outdated rule book in half.", fx={"free": 1}, b={"business": 2, "liberty": 2, "unions": -1}),
      O("Take a vacation", "none", "You earned it. The press notices.", b={"families": -1, "seniors": -1})])

card("minwage", "A $15 minimum wage", "dollar", "econ",
     "{S}'s minimum wage is {mw} an hour. Advocates want $15, phased in over three years. Small business groups say it'll cost jobs. The research says it depends on how high the new wage is compared with local pay.",
     [O("Sign the $15 bill", "bill", "Phase in $15 over three years.", side="D",
        fx={"inc": 0.9, "un": 0.12, "cost": 0.5}, sc={"inc": "pov", "un": "mw", "cost": "mw"},
        b={"unions": 6, "families": 5, "city": 4, "business": -8, "rural": -3},
        rip=[R(3, 2, "Small shops trim hours and nudge prices up", "Employers pass part of the cost on and schedule fewer hours. How much depends on how far the new wage sits above local pay.",
               fx={"un": 0.12, "cost": 0.5}, sc={"un": "mw", "cost": "mw"}, b={"business": -2}, src=["cbo_mw"]),
             R(6, 3, "Low-wage job counts hold, but kiosks spread", "Across 138 state increases, the number of low-wage jobs held steady; some routine work shifted to machines.",
               fx={"inc": 0.4, "un": 0.06}, sc={"inc": "pov", "un": "mw"}, src=["cengiz"])],
        src=["cbo_mw", "cengiz"]),
      O("Phase it in slowly, tied to local wages", "bill", "Smaller steps, lower in poorer counties.", side="both",
        fx={"inc": 0.4, "un": 0.04}, sc={"inc": "pov", "un": "mw"},
        b={"unions": 2, "families": 2, "business": -2},
        rip=[R(4, 2, "Employers adjust without much fuss", "Small, predictable increases give businesses time to plan.", fx={"inc": 0.2}, sc={"inc": "pov"})],
        src=["cengiz"]),
      O("Leave it alone", "none", "The market sets wages.",
        b={"unions": -4, "families": -3, "city": -2, "business": 3, "liberty": 2},
        rip=[R(4, 2, "Advocates take it to the ballot, and voters pass it", "In initiative states, voters can go around a governor who won't act. Missouri (2018) and Florida (2020) both raised wages that way.",
               fx={"inc": 0.6, "un": 0.08}, sc={"inc": "pov", "un": "mw"}, b={"business": -3, "unions": 2, "families": 2}, iff="ini")])],
     when=lambda s: None if s["mw"] >= 15 else 1 + (15 - s["mw"]) / 7.75)

card("rent", "Rents are up 9%", "key", "econ",
     "{rent} of households in {S} rent. Tenant groups want a statewide cap on increases. Builders say the problem is that you can't build anything.",
     [O("A statewide rent cap", "bill", "Cap yearly increases at 7% plus inflation, like Oregon.", side="D",
        fx={"cost": -1.2}, sc={"cost": "rent"}, b={"city": 7, "families": 4, "business": -8, "liberty": -4, "suburb": -3},
        rip=[R(3, 2, "Landlords convert apartments to condos", "In San Francisco, landlords covered by rent control cut rental supply 15%.",
               fx={"cost": 0.8, "free": -1}, sc={"cost": "rent"}, src=["rentctl"]),
             R(7, 3, "Fewer new apartments; newcomers pay more", "Less supply pushed San Francisco's citywide rents up 5.1%. People already in their units are protected; everyone else pays.",
               fx={"cost": 1.2, "inc": -0.2}, sc={"cost": "rent"}, b={"city": -3}, src=["rentctl"])],
        src=["oregon", "rentctl"]),
      O("Legalize more homes by right", "bill", "If it meets the building code, it gets built. Starts the Homes by right fix.", side="both",
        adv="homes", fx={"free": 1}, b={"city": 3, "business": 3, "suburb": -4, "liberty": 3},
        rip=[R(4, 2, "Builders file for duplexes and small apartments", "When the rules allow more homes, permits follow.", fx={"cost": -0.6}, sc={"cost": "rent"}),
             R(8, 3, "Rents flatten as new homes open", "Supply takes time, then it compounds.", fx={"cost": -1.0, "inc": 0.2}, sc={"cost": "rent"}, b={"city": 3, "families": 2})]),
      O("Rental vouchers for low-income tenants", "bill", "Help people pay rent; build nothing.", side="D",
        fx={"rb": -0.5, "cost": -0.4}, sc={"cost": "rent"}, b={"families": 4, "city": 3, "rural": -2, "liberty": -3},
        rip=[R(3, 2, "Rents creep up where vouchers cluster", "With the same number of apartments and more money chasing them, some of the subsidy shows up in rents.",
               fx={"cost": 0.3}, sc={"cost": "rent"})]),
      O("Stay out of it", "none", "Not the state's job.", b={"city": -5, "families": -2, "liberty": 2, "business": 1})],
     when=lambda s: (100 - s["own"]) / 30)

card("megadeal", "A {inc} megadeal", "coins", "econ",
     "A manufacturer will build a plant in {S}, promising thousands of jobs, if the state hands over {inc} in tax credits. Two neighboring states are bidding too.",
     [O("Sign the deal", "bill", "Credits, land, roads and a ribbon-cutting.", side="both",
        fx={"rb": -0.7, "un": -0.08}, b={"business": 5, "unions": 4, "rural": 3, "liberty": -6, "city": -2, "families": -1},
        rip=[R(3, 2, "The company scales back its hiring", "Wisconsin promised Foxconn $2.85 billion for 13,000 jobs. The deal was later cut to 1,454 jobs.",
               fx={"un": 0.06}, b={"unions": -3, "rural": -2}, src=["foxconn"]),
             R(6, 3, "Other companies want the same deal", "Most incented firms would have come anyway. Once you pay one, everyone asks.",
               fx={"rb": -0.4, "free": -1}, src=["bartik"])],
        src=["foxconn", "bartik"]),
      O("Cut taxes and red tape for everyone instead", "bill", "No special deal. Lower the business tax and shorten every approval.", side="R",
        fx={"tax": -1.5, "rb": -0.5, "free": 2}, b={"business": 3, "liberty": 4, "unions": -2},
        rip=[R(6, 2, "Smaller firms quietly expand", "Broad, permanent changes help companies you've never heard of, which is most of them.",
               fx={"un": -0.12, "inc": 0.4}, b={"business": 2})]),
      O("Walk away", "none", "No corporate welfare.", b={"business": -3, "unions": -3, "rural": -2, "liberty": 4},
        rip=[R(2, 2, "The plant goes to a neighboring state", "Headlines for a week. Research says incentives sway only 2 to 25% of these decisions.",
               b={"unions": -2, "rural": -1}, src=["bartik"])])],
     when=lambda s: 1.1)

card("stadium", "The team wants a stadium", "flag", "econ",
     "{S}'s biggest pro team says it needs a new stadium, mostly paid for by the state, or it will move.",
     [O("Pay for it", "bill", "Bonds and a hotel tax.", side="both",
        fx={"rb": -0.5, "tax": 0.4}, b={"business": 2, "suburb": 3, "liberty": -6, "families": -2},
        rip=[R(4, 2, "The promised development doesn't show up", "A survey of 130+ studies finds very limited economic impact from stadiums.", b={"liberty": -1, "families": -1}, src=["stadium"]),
             R(8, 3, "The team asks for renovations", "The lease has a clause for that.", fx={"rb": -0.2})],
        src=["stadium"]),
      O("Lend it, with clawbacks", "bill", "A loan the team repays from ticket revenue.", side="both",
        fx={"rb": -0.15}, b={"business": 1, "suburb": 1, "liberty": -1}),
      O("Let it walk", "none", "Billionaires can build their own buildings.", b={"suburb": -4, "business": -2, "liberty": 5},
        rip=[R(3, 2, "The team leaves; fans grieve", "Studies find spending moves to other entertainment, so the state economy barely notices.", b={"suburb": -2}, src=["stadium"])])],
     when=lambda s: 0.7)

card("cannabis", "Legalize cannabis?", "lantern", "social",
     "Cannabis is {canshort} in {S}. A bill would legalize it for adults 21 and older and tax it.",
     [O("Legalize and tax it", "bill", "Licensed stores, a 10% tax, record sealing for old possession charges.", side="both",
        fx={"rb": 0.4, "free": 3, "safe": -0.4}, b={"city": 5, "liberty": 5, "families": 1, "seniors": -4, "rural": -3},
        rip=[R(3, 2, "Licenses go to a few big operators", "Tight license caps turn a new market into a club.", fx={"free": -1}, b={"liberty": -2}),
             R(6, 3, "The illicit market hangs on where taxes run high", "High taxes, compliance costs and local store bans keep the old market alive.",
               fx={"safe": 0.3, "rb": -0.1}, src=["can_ballot"])]),
      O("Decriminalize possession only", "bill", "No arrests for small amounts; no stores.", side="both",
        fx={"free": 2, "safe": -0.2}, b={"liberty": 2, "city": 3, "seniors": -1}),
      O("Keep the law as it is", "none", "Not on your watch.", b={"liberty": -4, "city": -3, "seniors": 2, "rural": 1},
        rip=[R(5, 2, "Voters legalize it at the ballot anyway", "Ohio voters did exactly that in November 2023, with 57%. 13 states legalized by citizen initiative.",
               fx={"free": 2, "rb": 0.2}, b={"liberty": 2, "city": 2}, iff="ini", src=["can_ballot"])])],
     when=lambda s: None if s["can"] == "allowed" else 1.8)

card("medicaid", "Expand Medicaid?", "heart", "social",
     "{S} is one of 10 states that never expanded Medicaid. The federal government would pay 90% of the cost of covering low-income adults.",
     [O("Expand it", "bill", "Cover adults up to 138% of the poverty line.", side="D",
        fx={"rb": -0.3, "serv": 3, "inc": 0.2}, b={"families": 7, "rural": 2, "seniors": 1, "liberty": -5, "business": -2},
        rip=[R(3, 2, "Rural hospitals' finances stabilize", "Research finds expansion cut uncompensated care and hospital closures, most in rural areas.",
               fx={"serv": 1, "un": -0.04}, b={"rural": 2}, src=["medicaid"]),
             R(8, 3, "Federal rules change; the state's admin bill grows", "Work requirements for expansion adults start in 2027. Paperwork costs money, and some people fall off.",
               fx={"rb": -0.2, "serv": -0.5})],
        src=["medicaid"]),
      O("Expand, with work requirements", "bill", "Cover them if they work, study or volunteer.", side="both",
        fx={"rb": -0.25, "serv": 2}, b={"families": 3, "rural": 2, "liberty": -2},
        rip=[R(4, 2, "Thousands lose coverage over paperwork", "Arkansas's 2018 work requirement dropped more than 18,000 people, mostly for missed reporting, not for not working.",
               fx={"serv": -1}, b={"families": -3})]),
      O("Don't expand", "none", "Federal money comes with strings.", b={"families": -5, "liberty": 3, "rural": -1},
        rip=[R(4, 2, "A rural hospital closes", "Hospitals in non-expansion states carry more unpaid care.", fx={"serv": -1.5, "un": 0.03}, b={"rural": -4}, src=["medicaid"])])],
     when=lambda s: None if s["med"] else 2.0)

card("taxcut", "Cut the income tax", "wallet", "econ",
     "{S}'s top income tax rate is {it}. Your allies want a big cut and say growth will pay for it.",
     [O("A big cut now", "bill", "Slash rates and trust growth to cover the cost.", side="R",
        fx={"tax": -5, "rb": -2.2}, sc={"tax": "it", "rb": "it"}, b={"business": 6, "suburb": 3, "liberty": 4, "unions": -5, "families": -2, "city": -2},
        rip=[R(4, 2, "Growth doesn't fill the hole", "Kansas cut its top rate in 2012. Growth lagged its neighbors, and a Republican legislature raised taxes again in 2017.",
               fx={"rb": -0.5}, src=["kansas"]),
             R(8, 3, "Schools and roads absorb the shortfall", "When the revenue doesn't come, services pay.", fx={"serv": -2}, b={"suburb": -2, "families": -2})],
        src=["kansas"]),
      O("Phase it down as revenue allows", "bill", "Cut a step each year that revenue beats a trigger.", side="both",
        fx={"tax": -2, "rb": -0.5}, sc={"tax": "it"}, b={"business": 3, "liberty": 2},
        rip=[R(6, 2, "The triggers hit; another step down", "Cuts that wait for the money don't blow holes.", fx={"tax": -1}, sc={"tax": "it"}, b={"business": 1})]),
      O("Hold rates", "none", "Fix the basics first.", b={"business": -2, "liberty": -1})],
     when=lambda s: None if s["inctax"] <= 0 else 0.8 + s["inctax"] / 5)

card("newtax", "A tax on the rich?", "wallet", "econ",
     "{S} has no income tax, and people here are proud of it. A coalition wants a capital gains tax on the wealthy, like Washington's.",
     [O("Pass the capital gains tax", "bill", "7% on gains over $250,000.", side="D",
        fx={"rb": 1, "tax": 1, "free": -2}, b={"unions": 4, "families": 2, "business": -7, "liberty": -6, "rural": -3}, bs={"business": "notax", "rural": "notax"},
        rip=[R(3, 2, "It's in court: is it an income tax in disguise?", "Washington's survived; its Supreme Court upheld it in 2023. Yours is tied up for a year.", b={"business": -1}, src=["wa_cg"]),
             R(6, 3, "A few wealthy residents move, and get headlines", "Millionaires actually move less than everyone else. Taxes play a small role, but each departure makes the news.",
               fx={"rb": -0.2}, b={"business": -2}, src=["migration"])],
        src=["wa_cg", "migration"]),
      O("Keep the no-income-tax tradition", "none", "Not here, not ever.", b={"business": 3, "liberty": 4, "rural": 2, "unions": -2}),
      O("Raise the sales tax instead", "bill", "Spread it around.", side="both",
        fx={"cost": 1, "rb": 1}, b={"families": -4, "seniors": -2, "city": -2})],
     when=lambda s: 1.6 if s["inctax"] <= 0 else None)

card("grocery", "Take the tax off groceries?", "wallet", "econ",
     "{S} still taxes groceries. Families feel it every week. Economists left and right say there are better-aimed ways to help.",
     [O("Repeal it", "bill", "No sales tax on food.", side="both",
        fx={"cost": -0.8, "rb": -0.6}, b={"families": 6, "seniors": 3, "rural": 2, "city": 2, "unions": -2},
        rip=[R(4, 2, "The revenue hole lands on schools and cities", "Most of the savings went to middle-income families, who could already afford groceries.",
               fx={"serv": -1}, src=["grocery"])], src=["grocery"]),
      O("A targeted credit instead", "bill", "A refundable credit for low-income households.", side="both",
        fx={"rb": -0.2, "cost": -0.4}, b={"families": 3, "liberty": 1}, src=["grocery"]),
      O("Keep it", "none", "It funds the budget.", b={"families": -3, "seniors": -1})],
     when=lambda s: 1.5 if s["groc"] else None)

card("forfeiture", "Police kept a waitress's tip money", "scales", "social",
     "A state trooper seized $9,000 in cash from a waitress driving home. She was never charged. Under {S} law, the agency keeps it.",
     [O("Require a conviction before the state keeps property", "bill", "Like New Mexico in 2015.", side="both",
        fx={"free": 4, "safe": 0.1}, b={"liberty": 6, "city": 3, "rural": 2, "seniors": -2, "suburb": -2},
        rip=[R(3, 2, "Police budgets lose forfeiture money", "Agencies that counted on seizures have to ask for it in the budget instead.", fx={"rb": -0.1}),
             R(6, 3, "No crime wave follows", "New Mexico abolished civil forfeiture unanimously; police still forfeit property after convictions.", src=["forfeit"])],
        src=["forfeit"]),
      O("Add reporting rules only", "bill", "Agencies post what they take.", side="both", fx={"free": 1}, b={"liberty": 1}),
      O("Keep it", "none", "It hurts drug dealers.", b={"liberty": -4},
        rip=[R(3, 2, "Another seizure goes viral", "Governments have forfeited at least $82 billion since 2000.", fx={"free": -1}, b={"liberty": -2, "city": -2}, src=["forfeit"])])],
     when=lambda s: 1.05)

card("police", "A police shooting on video", "megaphone", "social",
     "A video of a police shooting in {city} has a million views. Protesters want accountability. Police unions want backup.",
     [O("Body cameras, and no qualified immunity in state court", "bill", "Colorado's 2020 law.", side="D",
        fx={"free": 2, "safe": 0.4, "rb": -0.15}, b={"city": 6, "liberty": 4, "rural": -4, "suburb": -2, "seniors": -2},
        rip=[R(4, 2, "Departments struggle to recruit", "Officers say the liability scares people off.", fx={"safe": 0.5}, b={"suburb": -2}),
             R(6, 3, "Complaints fall; use of force doesn't move much", "Across 30 studies, cameras cut complaints about 17%, with no clear drop in use of force.",
               fx={"safe": -0.2}, src=["bodycam"])],
        src=["colorado", "bodycam"]),
      O("Back the police: fund more officers", "bill", "Hiring bonuses and new cruisers.", side="R",
        fx={"rb": -0.3, "safe": -0.8}, b={"rural": 4, "suburb": 4, "seniors": 3, "city": -6, "liberty": -3}),
      O("Independent investigations of police shootings", "bill", "The attorney general handles them, not the local prosecutor.", side="both",
        fx={"free": 1}, b={"city": 3, "liberty": 2, "rural": -1})],
     when=lambda s: 0.5 + s["urban"] / 100)

card("schools", "School choice", "book", "social",
     "Parents want options. The teachers' unions say vouchers drain public schools. Your allies want Arizona's universal accounts.",
     [O("Universal education savings accounts", "bill", "Every family gets the state's per-pupil money to spend on any school.", side="R",
        fx={"free": 4, "rb": -0.5}, b={"liberty": 6, "families": 3, "suburb": -2, "unions": -8, "rural": -3},
        rip=[R(3, 2, "The cost runs far past projections", "Arizona projected $33 million. The first year cost $587 million; 71% of users hadn't been in public school.",
               fx={"rb": -0.6}, b={"liberty": -1}, src=["az_esa"]),
             R(6, 3, "Micro-schools and co-ops open", "New options take a few years to show up.", fx={"free": 1}, b={"families": 2})],
        src=["az_esa"]),
      O("Vouchers for low-income kids only", "bill", "Start with the families with the fewest options.", side="both",
        fx={"rb": -0.15, "free": 1}, b={"families": 3, "unions": -3, "liberty": 2}),
      O("Raise teacher pay instead", "bill", "Better teachers in the schools we have.", side="D",
        fx={"rb": -0.6, "serv": 2}, b={"unions": 6, "suburb": 2, "liberty": -3, "business": -2, "seniors": -2})],
     when=lambda s: 1.1)

card("teachers", "Teachers threaten to strike", "people", "social",
     "Teachers say pay has fallen behind for a decade. They've voted to walk out in two weeks unless they get a 5% raise.",
     [O("Give the raise", "bill", "5% for teachers.", side="both",
        fx={"rb": -0.6, "serv": 1.5}, b={"unions": 7, "suburb": 2, "families": 2, "liberty": -4, "business": -3, "seniors": -2}, bs={"unions": "uni"}),
      O("Offer 2%, tied to cuts elsewhere", "bill", "Meet them partway.", side="both",
        fx={"rb": -0.2, "serv": 0.5}, b={"unions": 2, "liberty": 1}),
      O("Hold firm", "none", "The budget is the budget.", b={"unions": -8, "families": -3, "suburb": -3, "liberty": 2}, bs={"unions": "uni"},
        then="strike")],
     when=lambda s: 0.5 + s["union"] / 15)

card("strike", "Schools are closed: the strike is on", "people", "social",
     "Teachers walked out. Every school in {S} is closed. Parents are scrambling for child care.",
     [O("Settle at their number", "bill", "5% and everybody goes back.", side="both",
        fx={"rb": -0.7, "serv": 1}, b={"unions": 6, "families": 2, "liberty": -4, "business": -3, "seniors": -2}),
      O("Wait them out", "none", "They'll crack before you do.", b={"unions": -6, "families": -6, "suburb": -5},
        rip=[R(1, 2, "The strike ends at their number anyway", "West Virginia's teachers struck for nine days in 2018 and won a 5% raise, for all state workers.",
               fx={"rb": -0.8, "serv": 1}, b={"unions": 2}, src=["wv_strike"])])])

card("pension", "The pension fund is short", "chart", "gov",
     "Like most states, {S}'s pension fund is short of what it owes retirees. The actuaries want bigger payments now.",
     [O("Pay it down now", "budget", "Make the full payment, even though it squeezes everything else.",
        fx={"rb": -1.0, "serv": -0.8}, b={"seniors": 3, "unions": 3, "liberty": 2, "families": -2},
        rip=[R(8, 3, "Ratings agencies upgrade {S}", "Paying down debt lowers what the state pays to borrow.", fx={"rb": 0.6}, b={"business": 2})],
        src=["pension"]),
      O("Kick the can", "none", "Pay the minimum. Markets might bail us out.",
        rip=[R(4, 2, "Required payments jump", "The bill grows while you wait. States are still more than $1 trillion short.", fx={"rb": -0.8}, src=["pension"]),
             R(8, 3, "A credit downgrade", "Borrowing gets more expensive for every project after this.", fx={"rb": -0.4}, b={"business": -2})]),
      O("New hires get 401(k)-style plans", "bill", "Current retirees keep what they were promised.", side="R",
        fx={"rb": -0.2}, b={"unions": -6, "liberty": 4, "business": 2}, bs={"unions": "uni"},
        rip=[R(8, 3, "The liability stops growing", "Slow to show, then it compounds.", fx={"rb": 0.7})])],
     when=lambda s: 0.9)

card("roads", "Roads and bridges are crumbling", "road", "gov",
     "Engineers have a growing list of {S} bridges rated poor, and the gas tax hasn't kept up with the repair bill.",
     [O("Raise the gas tax", "bill", "10 cents a gallon, dedicated to repairs.", side="both",
        fx={"tax": 1, "cost": 0.4, "serv": 2}, b={"rural": -3, "business": 1, "unions": 2},
        rip=[R(4, 2, "Fewer blown tires, faster freight", "Smooth roads save drivers and truckers money.", fx={"inc": 0.2, "cost": -0.2})]),
      O("Toll new lanes and charge heavy trucks", "bill", "The people who use it pay for it.", side="both",
        fx={"serv": 1, "cost": 0.3}, b={"suburb": -3, "liberty": 1, "business": -1}),
      O("Defer the maintenance", "none", "Patch the potholes and move on.",
        rip=[R(4, 2, "The repair bill grows", "Deferred pavement upkeep can cost several times more later.", fx={"rb": -0.6}, src=["roads"]),
             R(8, 3, "A bridge closes; detours add an hour", "Things you don't maintain fail on their own schedule.", fx={"serv": -2, "un": 0.04}, b={"rural": -3, "business": -2})])],
     when=lambda s: 1.0 + (100 - s["urban"]) / 100)

card("disaster", "{Hz} hits {S}", "torch", "gov",
     "{Hz} has knocked out power and roads across a third of {S}. Prices for generators, water and hotel rooms are spiking.",
     [O("Freeze prices: ban gouging", "order", "Emergency order: no price increases on essentials.",
        b={"families": 4, "seniors": 3, "liberty": -3},
        rip=[R(1, 2, "Shelves stay empty", "Price caps discourage outside suppliers from rushing goods in. Newer research says these laws are rarely enforced, so the effect may be small either way.",
               fx={"serv": -0.8, "cost": 0.3}, b={"families": -2}, src=["gouging"])], src=["gouging"]),
      O("Waive licenses so out-of-state crews can work", "order", "Linemen, roofers and nurses licensed elsewhere can start today.",
        fx={"free": 2, "serv": 1.5}, b={"liberty": 3, "rural": 3, "unions": -2},
        rip=[R(1, 2, "Repairs move faster than anyone expected", "More hands, sooner.", fx={"inc": 0.2})]),
      O("Draw the rainy-day fund for direct aid", "order", "Checks to families who lost homes and wages.",
        fx={"fund": -1, "serv": 1}, sc={"fund": "gf1"}, b={"families": 4, "rural": 3, "seniors": 2, "liberty": -1})])

card("opioid", "Opioid settlement money arrives", "heart", "social",
     "{S}'s share of the $50 billion national opioid settlements is arriving over the next 15 years. Everyone has plans for it.",
     [O("Treatment and recovery", "order", "Clinics, recovery housing, overdose reversal kits.",
        fx={"serv": 1.5, "safe": -0.3}, b={"families": 3, "rural": 3, "seniors": 1},
        rip=[R(6, 2, "Overdoses fall where treatment expanded", "Money spent on recovery builds on itself.", fx={"safe": -0.4, "un": -0.03})], src=["opioid"]),
      O("Plug the budget with it", "order", "Settlements allow up to 15% for unrelated uses. Take it all.",
        fx={"rb": 0.4}, b={"families": -3, "rural": -3},
        rip=[R(3, 2, "Families who lost kids call it a betrayal", "The agreements say at least 85% should go to treatment and prevention.", b={"families": -2, "rural": -2, "seniors": -1}, src=["opioid"])]),
      O("More police and prosecutors", "order", "Go after the dealers.", fx={"safe": -0.4}, b={"rural": 2, "suburb": 2, "city": -2, "liberty": -2})],
     when=lambda s: 0.8 + (100 - s["urban"]) / 150)

card("datacenter", "Data centers want power", "browser", "econ",
     "Tech companies want to build data centers in {S}. They want a sales tax break, and they'll need as much electricity as a city.",
     [O("Give the tax break, roll out the welcome mat", "bill", "Jobs building them, prestige, and a bigger tax base someday.", side="both",
        fx={"un": -0.05, "rb": -0.2}, b={"business": 4, "rural": 2, "seniors": -1},
        rip=[R(3, 2, "Electric bills rise as the grid builds out", "Someone pays for new power lines and plants. Unless the rules say otherwise, it's everybody.",
               fx={"cost": 0.8}, b={"seniors": -3, "families": -2}),
             R(6, 3, "Few permanent jobs once construction ends", "A data center runs on a few dozen people.", b={"rural": -2, "unions": -1})]),
      O("Make them pay for their own power", "bill", "Big users pay for 85% of the capacity they reserve, like Ohio's 2025 rule.", side="both",
        b={"seniors": 2, "families": 2, "business": -2},
        rip=[R(3, 2, "Some projects go elsewhere; bills stay steady", "The ones that come are the ones that pencil out.", fx={"cost": -0.2})],
        src=["datacenter"]),
      O("Pause new hookups by executive order", "order", "Nobody new connects until the grid catches up.", court=True,
        b={"business": -5, "liberty": -2, "seniors": 2})],
     when=lambda s: 0.75 + (0.85 if s["code"] in ("OH", "VA", "TX", "GA", "AZ", "IL", "PA", "IN", "NV", "OR") else 0))

card("homeless", "Encampments spread downtown", "door", "social",
     "Tents line the sidewalks in {city}. Business owners want them gone. Advocates say there's nowhere to go.",
     [O("Ban camping statewide", "bill", "The Supreme Court said states can, in 2024.", side="R",
        fx={"safe": -0.3, "free": -2}, b={"suburb": 4, "business": 4, "city": -3, "liberty": -2},
        rip=[R(3, 2, "Camps move instead of ending; jail costs rise", "Enforcement without anywhere to go moves the problem a few blocks.", fx={"rb": -0.2, "safe": 0.2})],
        src=["grantspass"]),
      O("Housing first", "bill", "Apartments first, treatment offered after.", side="D",
        fx={"rb": -0.4, "serv": 1}, b={"city": 4, "families": 2, "liberty": -2, "suburb": -3, "seniors": -2},
        rip=[R(6, 2, "Chronic homelessness drops where units exist", "Housing first works when there's housing.", fx={"safe": -0.3})]),
      O("Legalize cheap housing: rooming houses and tiny homes", "bill", "Bring back the housing that used to keep people off the street. Advances Homes by right.", side="both",
        adv="homes", fx={"free": 1, "cost": -0.3}, sc={"cost": "rent"}, b={"liberty": 3, "city": 2, "suburb": -2})],
     when=lambda s: 0.4 + s["urban"] / 100)

card("prison", "The prisons are full", "fence", "gov",
     "The corrections department says {S} needs a new 2,000-bed prison within three years.",
     [O("Build it", "bill", "Construction jobs in a rural county.", side="R",
        fx={"rb": -0.6}, b={"rural": 3, "suburb": 2, "unions": 2, "liberty": -4, "city": -3, "families": -1}),
      O("Treatment and probation instead, like Texas", "bill", "Spend a fraction on treatment beds and supervision.", side="both",
        fx={"rb": 0.3, "safe": -0.2, "free": 1}, b={"liberty": 4, "families": 2, "rural": -1},
        rip=[R(4, 2, "The prison population stops growing; crime keeps falling", "Texas did this in 2007, saved $1.6 billion or more, and closed 16 prisons.",
               fx={"safe": -0.2, "rb": 0.3}, src=["texas"])], src=["texas"]),
      O("Release people early with no plan", "order", "Fastest way to free up beds.", fx={"rb": 0.3, "safe": 0.8}, b={"suburb": -5, "seniors": -4})],
     when=lambda s: 0.9)

card("licensing", "Fined for braiding hair", "scroll", "social",
     "A woman was fined $1,000 for braiding hair without a cosmetology license, which takes 1,500 hours of school. None of it covers braiding.",
     [O("Recognize outside licenses and exempt simple trades", "bill", "Starts the Work licenses fix.", side="both",
        adv="lic", fx={"free": 2}, b={"liberty": 5, "families": 2, "business": 2, "unions": -2}, src=["az_lic"]),
      O("Exempt braiding only", "bill", "Fix this one.", side="both", fx={"free": 1}, b={"liberty": 2, "families": 1}),
      O("Keep the licenses", "none", "Standards protect consumers.", b={"liberty": -3},
        rip=[R(3, 2, "Licensed workers move to states that recognize them", "Arizona started recognizing outside licenses in 2019.", fx={"un": 0.02, "inc": -0.1}, src=["az_lic"])])],
     when=lambda s: 1.0)

card("rtw", "A right-to-work bill", "handshake", "econ",
     "Your allies want a right-to-work law: no one could be required to pay a union as a condition of a job. Union density in {S} is {union}.",
     [O("Sign it", "bill", "Make union dues voluntary.", side="R",
        fx={"free": 2, "inc": -0.3}, sc={"inc": "uni"}, b={"business": 6, "liberty": 4, "unions": -12}, bs={"unions": "uni"},
        rip=[R(6, 3, "Union membership slides", "Fewer members, less bargaining.", fx={"inc": -0.2}, sc={"inc": "uni"}, b={"unions": -2})],
        src=["sb5"]),
      O("Veto it", "none", "Not worth the war.", b={"unions": 5, "business": -4, "liberty": -2})],
     when=lambda s: None if s["rtw"] else 0.8 + (0.6 if s["p24"] > 0 else 0))

card("rtw_repeal", "Repeal right-to-work?", "handshake", "econ",
     "{S} is a right-to-work state. Unions want it repealed, the way Michigan did in 2023.",
     [O("Repeal it", "bill", "Let unions negotiate contracts that require dues.", side="D",
        fx={"free": -1, "inc": 0.2}, b={"unions": 10, "business": -6, "liberty": -4}, src=["mi_rtw"]),
      O("Keep it", "none", "It brought plants here.", b={"unions": -4, "business": 2, "liberty": 1})],
     when=lambda s: (0.6 + (0.7 if s["p24"] < 5 else 0)) if s["rtw"] else None)

card("proptax", "Homeowners revolt over property taxes", "key", "econ",
     "Home values jumped, so tax bills did too. Seniors on fixed incomes say they're being taxed out of their houses. {own} of {S} households own.",
     [O("A hard cap on assessments", "bill", "Like California's Prop 13.", side="both",
        fx={"tax": -2, "rb": -0.5}, b={"seniors": 7, "suburb": 5, "city": -4, "families": -3, "unions": -3},
        rip=[R(4, 2, "Long-time owners stop moving", "After Prop 13, yearly home sales fell from 16% of properties to 5%. Newcomers carry more of the load.",
               fx={"cost": 0.6, "free": -1}, b={"city": -2}, src=["prop13"]),
             R(8, 3, "Schools lean on the state budget", "Local revenue shrinks; the state backfills.", fx={"rb": -0.4})], src=["prop13"]),
      O("Targeted relief for seniors", "bill", "A credit for low- and middle-income seniors.", side="both",
        fx={"rb": -0.2}, b={"seniors": 4}),
      O("Do nothing", "none", "Values went up; so did their wealth.", b={"seniors": -5, "suburb": -4})],
     when=lambda s: s["own"] / 70)

card("college", "Free community college", "book", "social",
     "A coalition wants two years of community college or trade school free for every high school graduate, like Tennessee Promise.",
     [O("Pass it", "bill", "Last-dollar scholarships plus a mentor.", side="both",
        fx={"rb": -0.3, "serv": 1}, b={"families": 5, "suburb": 2, "liberty": -3, "business": -1, "seniors": -1},
        rip=[R(6, 2, "Enrollment and degrees rise", "Tennessee Promise raised enrollment 5.4 points, and researchers think it pays for itself.", fx={"inc": 0.3}, src=["tnpromise"])],
        src=["tnpromise"]),
      O("Fund apprenticeships and trades instead", "bill", "Pay employers to train.", side="both",
        fx={"rb": -0.2, "un": -0.05}, b={"rural": 3, "unions": 2, "business": 2}),
      O("Skip it", "none", "College isn't the state's job.", b={"families": -2, "liberty": 1})],
     when=lambda s: 0.8)

card("bags", "Ban plastic bags?", "globe", "social",
     "Environmental groups want a statewide plastic bag ban.",
     [O("Ban them", "bill", "Paper or reusable only.", side="D",
        fx={"free": -2}, b={"city": 3, "liberty": -4, "business": -2},
        rip=[R(3, 2, "Trash-bag sales jump", "In California's bag bans, about 30% of the plastic came back as thicker trash bags.", b={"liberty": -1}, src=["bags"])], src=["bags"]),
      O("Ban local bans", "bill", "One rule statewide: no bans.", side="R", b={"city": -3, "business": 2}),
      O("Leave it to cities", "none", "Local control.", b={"city": -1})],
     when=lambda s: 0.4 + s["urban"] / 200)

card("foodtrucks", "Food trucks and home bakers", "door", "econ",
     "Cities in {S} ban food trucks near restaurants. Home bakers can't sell a loaf of bread without a commercial kitchen.",
     [O("Legalize them statewide", "bill", "A food truck licensed anywhere can park anywhere legal; cottage food is legal. Advances Starting a business.", side="both",
        adv="biz", fx={"free": 3, "un": -0.03}, b={"liberty": 5, "families": 3, "city": 2, "business": -4},
        rip=[R(4, 2, "Hundreds of tiny businesses register", "Small rules changes, lots of first businesses.", fx={"inc": 0.2})]),
      O("Leave it to cities", "none", "Chicago's 200-foot ban was upheld in 2019. Cities can keep doing that.", b={"liberty": -2}, src=["foodtruck"])],
     when=lambda s: 0.9)

card("redflag", "A red-flag law", "fight", "social",
     "After a shooting, lawmakers want a red-flag law: judges could temporarily take guns from people found to be a danger.",
     [O("Sign it", "bill", "A family member or police can petition.", side="D",
        fx={"free": -2, "safe": -0.2}, b={"city": 4, "suburb": 3, "rural": -7, "liberty": -6},
        rip=[R(4, 2, "Most petitions involve suicide risk", "RAND finds limited evidence that red-flag laws reduce suicides and calls the evidence on mass shootings inconclusive.",
               fx={"safe": -0.1}, src=["erpo"])], src=["erpo"]),
      O("A due-process version", "bill", "A hearing first, a lawyer for the respondent, penalties for false claims.", side="both",
        fx={"free": -1, "safe": -0.1}, b={"suburb": 2, "rural": -2, "liberty": -1}),
      O("Veto it", "none", "Due process first.", b={"rural": 3, "liberty": 2, "suburb": -3, "city": -3})],
     when=lambda s: 0.95)

card("cleanslate", "Old records, closed doors", "halo", "social",
     "Thousands of people in {S} with decades-old convictions can't pass a background check. Clearing a record takes a petition, and almost nobody files one.",
     [O("Automatic record sealing", "bill", "Starts the Clean slate fix.", side="both",
        adv="slate", fx={"free": 1}, b={"liberty": 3, "families": 3, "city": 3, "suburb": -2, "seniors": -2}, src=["cleanslate"]),
      O("Make the petition cheaper", "bill", "Cut the fee and the paperwork.", side="both", fx={"free": 0.5}, b={"families": 1}),
      O("Leave it", "none", "Actions have consequences.", b={"families": -1})],
     when=lambda s: 0.95)

FOLLOWUPS = {"strike"}
FIXED = {"budget", "budget_bad", "quiet", "disaster"}

HAZ = {}
for c in "FL LA MS AL TX SC NC GA HI".split():
    HAZ[c] = "A hurricane"
for c in "CA OR WA ID MT CO NM AZ NV UT".split():
    HAZ[c] = "A wildfire"
for c in "OK KS NE AR TN MO IA IN IL".split():
    HAZ[c] = "A tornado outbreak"
for c in "OH KY WV PA VT NJ NY CT MA RI MD DE VA MI WI".split():
    HAZ[c] = "Major flooding"
for c in "ND SD MN ME NH WY".split():
    HAZ[c] = "An ice storm"
HAZ["AK"] = "A major earthquake"

# Largest city, for card text.
CITY = {"AL": "Birmingham", "AK": "Anchorage", "AZ": "Phoenix", "AR": "Little Rock", "CA": "Los Angeles", "CO": "Denver",
        "CT": "Hartford", "DE": "Wilmington", "FL": "Miami", "GA": "Atlanta", "HI": "Honolulu", "ID": "Boise", "IL": "Chicago",
        "IN": "Indianapolis", "IA": "Des Moines", "KS": "Wichita", "KY": "Louisville", "LA": "New Orleans", "ME": "Portland",
        "MD": "Baltimore", "MA": "Boston", "MI": "Detroit", "MN": "Minneapolis", "MS": "Jackson", "MO": "St. Louis",
        "MT": "Billings", "NE": "Omaha", "NV": "Las Vegas", "NH": "Manchester", "NJ": "Newark", "NM": "Albuquerque",
        "NY": "New York City", "NC": "Charlotte", "ND": "Fargo", "OH": "Columbus", "OK": "Oklahoma City", "OR": "Portland",
        "PA": "Philadelphia", "RI": "Providence", "SC": "Charleston", "SD": "Sioux Falls", "TN": "Nashville", "TX": "Houston",
        "UT": "Salt Lake City", "VT": "Burlington", "VA": "Richmond", "WA": "Seattle", "WV": "Charleston", "WI": "Milwaukee",
        "WY": "Cheyenne"}

TILE = {"AK": (0, 0), "ME": (0, 10), "VT": (1, 9), "NH": (1, 10),
        "WA": (2, 0), "ID": (2, 1), "MT": (2, 2), "ND": (2, 3), "MN": (2, 4), "IL": (2, 5), "WI": (2, 6), "MI": (2, 7), "NY": (2, 8), "RI": (2, 9), "MA": (2, 10),
        "OR": (3, 0), "NV": (3, 1), "WY": (3, 2), "SD": (3, 3), "IA": (3, 4), "IN": (3, 5), "OH": (3, 6), "PA": (3, 7), "NJ": (3, 8), "CT": (3, 9),
        "CA": (4, 0), "UT": (4, 1), "CO": (4, 2), "NE": (4, 3), "MO": (4, 4), "KY": (4, 5), "WV": (4, 6), "VA": (4, 7), "MD": (4, 8), "DE": (4, 9),
        "AZ": (5, 1), "NM": (5, 2), "KS": (5, 3), "AR": (5, 4), "TN": (5, 5), "NC": (5, 6), "SC": (5, 7),
        "OK": (6, 3), "LA": (6, 4), "MS": (6, 5), "AL": (6, 6), "GA": (6, 7),
        "HI": (7, 0), "TX": (7, 3), "FL": (7, 8)}

CAN_SHORT = {"allowed": "legal for adults", "medical-only": "legal for medical use only", "not-permitted": "illegal"}


def _money_m(m):
    """$ millions -> words."""
    if m >= 1000:
        return f"${m / 1000:.1f} billion".replace(".0 billion", " billion")
    return f"${int(round(m)):,} million"


def _avg_union(e):
    u, u0 = e.get("union"), e.get("union_2024")
    if u is None:
        return u0
    return round((u + u0) / 2, 1) if u0 is not None else u


def raw(code):
    d, p, e = DEMO["states"][code], POL["states"][code], ECO["states"][code]
    can = CAN["states"][code]["adult-use"]["status"]
    union = _avg_union(e)
    leg = p["senate"] if p["senate"] == p["house"] and p["senate"] in ("R", "D") else "split"
    if code == "NE":
        leg = "R"
    own = round((d["own"] + DEMO.get("own2024", {}).get(code, d["own"])) / 2, 1) if isinstance(DEMO.get("own2024"), dict) else d["own"]
    return {"code": code, "name": p["name"], "pop": d["pop"], "mhi": d["mhi"], "poverty": d["poverty"], "urban": d["urban"],
            "over65": d["over65"], "own": own, "age": d["age"], "un": e["unemp"], "union": union, "inctax": e["inctax"],
            "flat": e.get("flat", False), "sales": e["salestax"], "gf": e["gf"], "rainy": e["rainy"], "rainy_m": e["rainy_m"],
            "p24": p["pres24"], "leg": leg, "sen": p["senate"], "hou": p["house"],
            "sup": p["supermajority_party"] if p.get("supermajority") else None, "gov": p["gov"],
            "ini": p["initiative"] != "none", "ref": bool(p["referendum"]), "recall": bool(p["recall"]),
            "med": bool(p["medicaid"]), "rtw": bool(p["rtw"]), "mw": float(p["minwage"]), "groc": bool(p["grocerytax"]),
            "can": can}


def factors(s):
    clamp = lambda x, a, b: max(a, min(b, x))
    return {"rent": round((100 - s["own"]) / 34, 3),
            "mw": round(clamp((15 - s["mw"]) / 7.75 * (77000 / s["mhi"]), 0, 2), 3),
            "pov": round(s["poverty"] / 12.5, 3),
            "uni": round(clamp(s["union"] / 10, 0.3, 2.2), 3),
            "rur": round((100 - s["urban"]) / 20, 3),
            "sen": round(s["over65"] / 18, 3),
            "it": round(clamp(s["inctax"] / 5, 0.3, 2.2), 3),
            "notax": 2.0 if s["inctax"] <= 0 else 1.0,
            "gf1": round(s["gf"] / 100, 1)}


def shares(s):
    w = {"rural": (100 - s["urban"]) * 0.9, "suburb": s["own"] * 0.45, "city": (100 - s["own"]) * 0.6 + s["urban"] * 0.1,
         "seniors": s["over65"] * 1.4, "business": 7 + (100 - s["union"]) * 0.02, "unions": s["union"] * 1.3 + 3,
         "families": s["poverty"] * 1.6 + 4, "liberty": 5.0}
    t = sum(w.values())
    return {k: round(v / t, 4) for k, v in w.items()}


def deck(s):
    """The 11 cards this state gets, most relevant first, then spread out so similar ones don't bunch up."""
    scored = []
    for cid, fn in WHEN.items():
        r = fn(s)
        if r is not None:
            scored.append((r, cid))
    scored.sort(key=lambda x: (-x[0], x[1]))
    pick = [c for _, c in scored[:8]]
    rest = [c for _, c in scored[8:]]
    h = sum(ord(ch) * (i + 1) for i, ch in enumerate(s["code"]))
    while rest and len(pick) < 13:     # the rest rotate by state, so every state plays a little differently
        pick.append(rest.pop(h % len(rest)))
        h = h * 7 + 3
    out, last = [], None
    pool = pick[:]
    while pool:
        nxt = next((c for c in pool if CARDS[c]["cat"] != last), pool[0])
        pool.remove(nxt)
        out.append(nxt)
        last = CARDS[nxt]["cat"]
    return out


def free0(s):
    return 50 + (4 if s["inctax"] <= 0 else 0) + (2 if s["rtw"] else 0) + (2 if s["can"] == "allowed" else 0) - (2 if s["inctax"] > 6 else 0)


def state_rec(code):
    s = raw(code)
    rent = 100 - s["own"]
    v = {"S": s["name"], "mw": f"${s['mw']:.2f}", "it": ("no income tax" if s["inctax"] <= 0 else f"{s['inctax']:g}%"),
         "inc": _money_m(max(100, round(s["gf"] * 0.02 / 50) * 50)), "gf": _money_m(s["gf"]), "Hz": HAZ[code],
         "rent": f"{rent:.0f}%", "own": f"{s['own']:.0f}%", "union": f"{s['union']:g}%", "city": CITY[code],
         "canshort": CAN_SHORT[s["can"]]}
    fl = {"ini": s["ini"], "ref": s["ref"], "recall": s["recall"], "med": s["med"], "rtw": s["rtw"],
          "groc": s["groc"], "notax": s["inctax"] <= 0, "can": s["can"] == "allowed"}
    return {"c": code, "n": s["name"], "pop": s["pop"], "mhi": s["mhi"], "pov": s["poverty"], "urb": s["urban"],
            "o65": s["over65"], "own": s["own"], "age": s["age"], "un": s["un"], "uni": s["union"], "it": s["inctax"],
            "flat": s["flat"], "sales": s["sales"], "gf": s["gf"], "rainy": s["rainy"], "fund": s["rainy_m"],
            "p24": s["p24"], "leg": s["leg"], "sen": s["sen"], "hou": s["hou"], "sup": s["sup"], "gov": s["gov"],
            "mw": s["mw"], "can": s["can"], "fl": fl, "v": v, "f": factors(s), "sh": shares(s), "deck": deck(s),
            "free0": free0(s), "fixed": {"6": "disaster"}, "tile": TILE[code],
            "tv": POL["states"][code]["pres24_detail"]["total_votes"], "ag": AG.available(code, fl)}


def data_sources():
    """Field -> (label, as-of, url) for the page's data section."""
    out = []
    for name, src, keys in (("Population and people", DEMO, ("pop", "mhi", "poverty", "urban", "over65", "own")),
                            ("Economy and budget", ECO, ("unemp", "union", "inctax", "salestax", "gf", "rainy")),
                            ("Politics and law", POL, ("pres24", "senate", "supermajority", "initiative", "recall", "medicaid", "rtw", "minwage", "grocerytax"))):
        rows = []
        for k in keys:
            f = src["fields"].get(k, {})
            rows.append({"label": f.get("label", k), "when": f.get("vintage") or f.get("as_of") or "", "url": f.get("url", "")})
        out.append((name, rows))
    return out


def export():
    codes = sorted(DEMO["states"].keys())
    return {"states": {c: state_rec(c) for c in codes}, "blocs": BLOCS, "projects": PROJECTS, "cards": CARDS,
            "agenda": AG.AGENDA, "acats": AG.CATS, "src": sources(), "turns": TURNS, "days": DAYS}
