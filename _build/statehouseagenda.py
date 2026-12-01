"""Statehouse agenda: the proposals a governor can push, one a season (statehouse/index.html).

There are far more of these than a four-year term has room for, so the game is about choosing. Each one
names its research (keys in SRC below, entries in data/statehouse/sources.json). Paths are the routes a
proposal can take: a bill, a bill with a sunset clause, an executive order, a citizen ballot measure
(initiative states only), or a constitutional amendment the legislature refers to the voters.
"""

AGENDA = {}
GATE = {}

CATS = [
    ("process", "Process and oversight", "gavel"),
    ("elections", "Elections", "ballot"),
    ("econ", "Jobs and business", "coins"),
    ("taxes", "Taxes and spending", "wallet"),
    ("housing", "Housing", "key"),
    ("health", "Health", "heart"),
    ("justice", "Justice and safety", "scales"),
    ("schools", "Schools", "book"),
    ("energy", "Energy", "lantern"),
]


def R(t, o, h, x, fx=None, b=None, sc=None, bs=None, iff=None, src=None):
    r = {"t": t, "o": o, "h": h, "x": x}
    for k, v in (("fx", fx), ("b", b), ("sc", sc), ("bs", bs), ("if", iff), ("src", src)):
        if v:
            r[k] = v
    return r


def A(aid, cat, ti, ic, tx, paths, fx=None, b=None, side=None, sc=None, bs=None, rip=None, src=None, mech=None,
      court=False, vadj=0, rel=0, only=None, skip=None, need=None):
    a = {"id": aid, "cat": cat, "ti": ti, "ic": ic, "tx": tx, "paths": paths.split()}
    for k, v in (("fx", fx), ("b", b), ("side", side), ("sc", sc), ("bs", bs), ("rip", rip), ("src", src),
                 ("mech", mech), ("vadj", vadj), ("rel", rel)):
        if v:
            a[k] = v
    if court:
        a["court"] = 1
    AGENDA[aid] = a
    # only=None means every state; an only list, even an empty one, limits it to the states named.
    GATE[aid] = (set(only.split()) if only is not None else None, set(skip.split()) if skip else set(), need)


def available(code, flags):
    out = []
    for aid in AGENDA:
        only, skip, need = GATE[aid]
        if only is not None and code not in only:
            continue
        if code in skip:
            continue
        if need and not flags.get(need):
            continue
        out.append(aid)
    return out


# ------------------------------------------------------------------ state lists (filled from the research)
# Each list is checked against the source named in the comment; see data/statehouse/sources.json.
L = {
    # Independent (non-politician) commissions draw the legislative maps. Ballotpedia, 2020 cycle.
    "redistrict_have": "AK AZ CA CO HI ID MI MT WA",
    # Increased legislative oversight of emergency powers, 2020-2023. Ballotpedia's count of 9 states.
    "emergency_have": "AR CO IN KS KY NY OH PA UT",
    # No ID requested at the polls. Ballotpedia, June 2025.
    "voterid_none": "CA HI IL ME MD MA MN NV NJ NM NY OR PA VT",
    # Automatic voter registration enacted. Ballotpedia, Nov 2025 (24 states and DC).
    "avr_have": "AK CA CO CT DE GA HI IL ME MD MA MI MN NV NJ NM NY OR PA RI VT VA WA WV",
    # Right-to-repair law for consumer electronics or farm gear. Faegre Drinker survey, July 2026.
    "repair_have": "CA CO CT MN NY OR TX WA",
    # Noncompetes void for most workers.
    "noncompete_ban": "CA MN ND OK WY WA",
    # No legal sports betting. CBS Sports, Nov 2026.
    "sports_none": "AL AK CA GA HI ID MN OK SC TX UT",
    "liquor_control": "AL ID IA ME MI MS MT NH NC OH OR PA UT VT VA WV WY",
    # No state earned income tax credit. NCSL, May 2026, plus Pennsylvania's 2025 credit.
    "eitc_none": "AL AK AZ AR FL GA ID KY MS NV NH NC ND SD TN TX WV WY",
    # Full practice authority for nurse practitioners. AANP, 2026 (27 states).
    "np_full": "AK AZ CO CT DE HI ID IA KS ME MD MA MN MT NE NV NH NM NY ND OR RI SD UT VT WA WY",
    # Pharmacists can prescribe hormonal birth control. KFF, Feb 2026 (36 states).
    "rx_bc": "AZ AR CA CO CT DE HI ID IL IN IA KY ME MD MA MI MN MT NE NV NH NJ NM NY NC OR RI SC SD TN UT VT VA WA WV WI",
    # A certificate-of-need program for hospitals and clinics. NCSL, 2021 (35 states).
    "con_have": "AL AK AR CT DE FL GA HI IL IN IA KY LA ME MD MA MI MS MO MT NE NV NJ NY NC OH OK OR RI SC TN VT VA WA WV",
    # A ban or partial ban on new nuclear plants. NEI, 2026 (10 states).
    "nuke_ban": "CA CT HI ME MA MN NY OR RI VT",
    # Concealed carry without a permit. Giffords and the Rockefeller Institute, 2026 (29 states).
    "permitless": "AL AK AZ AR FL GA ID IN IA KS KY LA ME MS MO MT NE NH ND OH OK SC SD TN TX UT VT WV WY",
}

# ------------------------------------------------------------------ process and oversight
A("sunset", "process", "Sunset reviews for every agency", "clock",
  "Every agency and licensing board has to justify itself on a schedule or it closes. Texas has run a sunset commission since 1977.",
  "bill sunset ballot", fx={"free": 1, "rb": 0.2}, b={"liberty": 3, "business": 2, "suburb": 1, "unions": -3}, side="both",
  rip=[R(4, 2, "The first sunset reviews close outdated boards",
         "Reviewers find boards nobody remembers creating and fold them into bigger agencies.",
         fx={"rb": 0.3, "free": 1}, b={"unions": -1, "business": 1}),
       R(8, 3, "Agencies start acting like they'll be reviewed",
         "Knowing a review is coming, agencies answer complaints faster and trim their own rules.", fx={"serv": 0.5})],
  src=["sunset"])

A("regcut", "process", "Make every rule expire unless it's re-adopted", "scroll",
  "Let the whole rule book lapse and bring back only the rules agencies can defend. Idaho did this in 2019.",
  "bill sunset ballot", fx={"free": 2, "un": -0.03}, b={"business": 4, "liberty": 4, "rural": 2, "unions": -3, "suburb": -1, "seniors": -1},
  side="both", mech="regcut",
  rip=[R(3, 2, "A few useful rules lapse with the useless ones",
         "Some safety and consumer rules have to be rewritten after something goes wrong.",
         fx={"safe": 0.3}, b={"suburb": -1, "seniors": -1})],
  src=["regcut"])

A("rainy", "process", "Automatic savings: bank part of every surplus", "dollar",
  "A rule that sends part of every surplus and every revenue spike to the rainy-day fund, so the next recession doesn't mean emergency cuts.",
  "bill ballot", fx={"fund": 0.5, "serv": -0.4}, sc={"fund": "gf1"},
  b={"seniors": 2, "business": 2, "liberty": 2, "suburb": 1, "unions": -2, "families": -1}, side="both", mech="rainy",
  src=["rainy"])

A("audit", "process", "Performance audits of every agency", "chart",
  "An independent auditor checks whether programs do what they promised, and publishes what it finds.",
  "bill order ballot", b={"liberty": 2, "suburb": 2, "business": 1, "unions": -2}, side="both", rel=-1,
  rip=[R(3, 2, "The audits find money", "Duplicate programs, unused buildings and contracts nobody checked turn up in the first reports.",
         fx={"rb": 0.5, "serv": 0.3}, b={"unions": -1}, src=["audit"])],
  src=["audit"])

A("incentives", "process", "Grade every business tax break", "coins",
  "Every business tax credit gets a public review: what it cost and what it bought. Breaks that don't pay get flagged for repeal.",
  "bill order ballot", b={"liberty": 3, "families": 1, "city": 1, "business": -3}, side="both",
  rip=[R(4, 2, "The reviews say most credits don't pay",
         "Analysts find most breaks rewarded companies for what they'd have done anyway. Lawmakers repeal the worst ones.",
         fx={"rb": 0.5, "tax": -0.3}, b={"business": -1, "liberty": 1}, src=["bartik"])],
  src=["incentives"])

A("redistrict", "process", "An independent commission draws the maps", "layers",
  "Take map drawing away from lawmakers and give it to a citizens' commission. It's a constitutional change, so voters have the last word.",
  "refer ballot", b={"suburb": 2, "city": 2, "liberty": 2, "families": 1, "rural": -1}, vadj=-12, rel=-6, mech="maps",
  skip=L["redistrict_have"], src=["redistrict"])

A("emergency", "process", "A 30-day limit on emergency orders", "clock",
  "Emergency orders end after 30 days unless lawmakers vote to extend them. Many legislatures took this power back after COVID.",
  "bill ballot", fx={"free": 1}, b={"liberty": 3, "rural": 2, "business": 1, "seniors": -2, "city": -1}, side="both", vadj=8, rel=3,
  skip=L["emergency_have"], src=["emergency"])

A("ethics", "process", "Ban lobbyist gifts and expose dark money", "scales",
  "Lobbyist meetings go on a public calendar, and groups spending on campaigns have to name their donors. Lawmakers hate it; voters don't.",
  "bill sunset ballot", b={"suburb": 3, "city": 2, "liberty": 2, "families": 1, "seniors": 1, "business": -2}, side="both", vadj=-10, rel=-4,
  src=["ethics"])

A("opencheck", "process", "Put every state dollar online", "browser",
  "A searchable checkbook of every payment, contract and salary. When you show results later, people can check them.",
  "bill order", b={"liberty": 2, "suburb": 1, "business": 1, "unions": -1}, side="both", mech="open", skip="OH",
  src=["opencheck"])

A("ballotrules", "process", "Make it harder to amend the constitution by petition", "ballot",
  "Raise the bar for citizen amendments to 60% of voters. Lawmakers like it, and it would make your laws harder to repeal. Voters have to approve it, though.",
  "refer", b={"business": 2, "rural": 1, "liberty": -3, "city": -3, "families": -2, "unions": -3, "suburb": -2},
  vadj=6, rel=2, mech="hardpet", need="ini", src=["ballotrules"])

A("compacts", "process", "Join every licensing compact", "handshake",
  "Nurses, doctors, counselors and teachers licensed in other compact states can work here without starting over.",
  "bill ballot", fx={"serv": 0.3, "un": -0.02}, b={"rural": 2, "seniors": 2, "families": 1, "liberty": 2, "unions": -4}, side="both",
  rip=[R(4, 2, "More nurses and counselors take jobs here",
         "Hospitals fill shifts with nurses from compact states, and counselors licensed elsewhere can see patients here by video.",
         fx={"serv": 0.5, "un": -0.02})],
  src=["compacts"])

# ------------------------------------------------------------------ elections
A("voterid", "elections", "Require photo ID to vote", "ballot",
  "Voters show a photo ID at the polls, with a free state ID for anyone who lacks one.",
  "bill ballot", b={"rural": 3, "seniors": 2, "suburb": 1, "business": 1, "city": -3, "families": -2, "unions": -2},
  side="R", only=L["voterid_none"], src=["voterid"])

A("autoreg", "elections", "Register voters automatically at the DMV", "ballot",
  "Anyone who gets a license or state ID is registered to vote unless they opt out.",
  "bill ballot", b={"city": 2, "families": 2, "unions": 1, "rural": -2, "liberty": -1, "business": -1},
  side="D", skip=L["avr_have"], src=["autoreg"])

A("rcv", "elections", "Open primaries and ranked-choice voting", "ballot",
  "One primary for everyone, the top four go to November, and voters rank them. Third-party candidates stop being spoilers. Both parties' leaders fight it.",
  "bill ballot", b={"liberty": 4, "suburb": 1, "city": 1, "rural": -2, "seniors": -1}, vadj=-8, rel=-2,
  skip="AK ME", src=["rcv"])

# ------------------------------------------------------------------ jobs and business
A("noncompete", "econ", "Ban noncompete agreements", "handshake",
  "Employers can't stop workers from taking a job with a competitor or starting their own business.",
  "bill ballot", fx={"inc": 0.2}, b={"city": 3, "families": 2, "unions": 2, "liberty": 1, "business": -5}, side="both",
  skip=L["noncompete_ban"], src=["noncompete"])

A("sportsbet", "econ", "Legalize sports betting", "coins",
  "Licensed sportsbooks and betting apps, taxed by the state.",
  "bill ballot", fx={"rb": 0.2, "free": 1}, b={"city": 2, "liberty": 2, "business": 1, "rural": 1, "seniors": -2, "families": -2},
  side="both", only=L["sports_none"],
  rip=[R(4, 2, "Money troubles rise where betting is easy",
         "Where online betting went legal, researchers found households investing less and overdrawing their bank accounts more.",
         fx={"inc": -0.1}, b={"families": -1}, src=["sportsbet_harm"])],
  src=["sportsbet"])

A("gigwork", "econ", "Make app drivers employees", "road",
  "Rideshare and delivery drivers get minimum wage, overtime and benefits as employees, not contractors.",
  "bill ballot", fx={"un": 0.03, "cost": 0.1}, b={"unions": 5, "families": 1, "business": -6, "liberty": -3, "city": -1},
  side="D", skip="CA",
  rip=[R(3, 2, "The app companies take it to the ballot, and win",
         "In initiative states the apps can go around you. California's did it in 2020 with Proposition 22.",
         fx={"un": -0.03, "cost": -0.1}, b={"unions": -2, "business": 2}, iff="ini", src=["gigwork"])],
  src=["gigwork"])

A("repair", "econ", "Right to repair farm gear and phones", "fence",
  "Makers have to sell parts, tools and manuals to owners and independent shops.",
  "bill ballot", fx={"cost": -0.1, "free": 1}, b={"rural": 4, "liberty": 2, "families": 1, "city": 1, "business": -4}, side="both", vadj=-4,
  skip=L["repair_have"], src=["repair"])

A("liquor", "econ", "Get the state out of selling liquor", "door",
  "{S} controls liquor sales. Sell the state's stake and license private stores instead.",
  "bill ballot", fx={"free": 1, "rb": -0.2}, b={"liberty": 4, "city": 2, "business": 2, "seniors": -1, "unions": -2}, side="both",
  only=L["liquor_control"],
  rip=[R(3, 2, "More stores, and pricier bottles at first",
         "Private stores open everywhere, but new fees push shelf prices up. Washington saw both after 2012.",
         fx={"cost": 0.1}, b={"seniors": -1}, src=["liquor"])],
  src=["liquor"])

A("filmcredit", "econ", "A bigger film tax credit", "flag",
  "Pay productions a share of what they spend here. Stars come to town; the bill comes to the budget.",
  "bill ballot", fx={"rb": -0.4}, b={"city": 2, "business": 1, "unions": 1, "liberty": -3}, side="both",
  rip=[R(4, 2, "Auditors say the credit doesn't pay for itself",
         "The state collects back only a small share of each dollar it gives away.",
         fx={"rb": -0.2}, b={"liberty": -1}, src=["filmcredit"])],
  src=["filmcredit"])

# ------------------------------------------------------------------ taxes and spending
A("eitc", "taxes", "A state earned income tax credit", "wallet",
  "A tax credit for low-wage workers, on top of the federal one. It rewards work and costs the budget.",
  "bill ballot", fx={"inc": 0.3, "rb": -0.5}, sc={"inc": "pov"}, b={"families": 4, "city": 2, "unions": 1, "liberty": -2, "suburb": -1, "business": -1},
  side="both", only=L["eitc_none"], src=["eitc"])

A("gasholiday", "taxes", "Suspend the gas tax for a summer", "road",
  "Drivers save at the pump for three months. Road money takes the hit.",
  "bill ballot", fx={"cost": -0.3, "rb": -0.3}, b={"rural": 3, "families": 2, "seniors": 1, "suburb": 1, "unions": -1, "liberty": -1},
  side="both",
  rip=[R(2, 2, "The gas tax comes back, and so does the price",
         "Most of the cut reached drivers, and it all came back the day the holiday ended. People remember the jump.",
         fx={"cost": 0.3}, b={"rural": -2, "families": -2, "suburb": -1}, src=["gasholiday"])],
  src=["gasholiday"])

A("pension401k", "taxes", "New public hires get a 401(k), not a pension", "chart",
  "Current workers keep their pensions. Everyone hired from now on gets a retirement account instead.",
  "bill ballot", b={"unions": -7, "liberty": 3, "business": 2, "seniors": -1}, side="R", skip="MI AK OK",
  rip=[R(6, 2, "Pension costs stop growing", "The state stops adding to promises it hasn't funded.", fx={"rb": 0.5}, src=["pension"]),
       R(10, 3, "Recruiting teachers and troopers gets harder",
         "Alaska made the switch in 2006. Twenty years later, short on workers, its lawmakers voted to bring pensions back.",
         fx={"serv": -0.6}, b={"suburb": -1, "seniors": -1}, src=["ak_pension"])],
  src=["ak_pension"])

A("homestead", "taxes", "Freeze property taxes for seniors", "key",
  "Homeowners over 65 pay no more than they pay today, for as long as they own the house.",
  "bill ballot", fx={"tax": -0.3}, b={"seniors": 6, "suburb": 1, "families": -2, "city": -2, "liberty": -1}, side="both",
  rip=[R(4, 2, "The bill moves to younger homeowners and renters",
         "Schools and counties still need the money, so rates rise on everyone who isn't frozen.",
         fx={"tax": 0.3}, b={"suburb": -2, "families": -1, "city": -1}, src=["homestead"])],
  src=["homestead"])

A("teacherpay", "schools", "Raise teacher pay 5%", "book",
  "A raise for every public school teacher, paid from the state budget.",
  "bill ballot", fx={"serv": 0.6, "rb": -0.8}, b={"unions": 5, "families": 2, "suburb": 2, "liberty": -3, "business": -2, "seniors": -2}, side="D",
  rip=[R(4, 2, "Fewer classrooms without a teacher", "Better pay helps districts fill openings and keep the teachers they have.",
         fx={"serv": 0.4}, src=["teacherpay"])],
  src=["teacherpay"])

# ------------------------------------------------------------------ housing
A("adu", "housing", "Backyard homes by right", "key",
  "Any homeowner can add a backyard cottage or garage apartment that meets the code, without a hearing.",
  "bill ballot", fx={"cost": -0.3}, sc={"cost": "rent"}, b={"city": 2, "families": 2, "liberty": 2, "seniors": 1, "suburb": -2},
  side="both", skip="CA",
  rip=[R(4, 2, "Garage apartments start going up", "Homeowners add small rentals all over the state, a few thousand a year and rising.",
         fx={"cost": -0.3}, sc={"cost": "rent"}, src=["adu"])],
  src=["adu"])

A("strhome", "housing", "Crack down on short-term rentals", "door",
  "Limit Airbnb-style rentals to a homeowner's own house, and fine the rest.",
  "bill ballot", fx={"cost": -0.1, "free": -1}, sc={"cost": "rent"}, b={"city": 2, "suburb": 2, "seniors": 1, "business": -2, "liberty": -3},
  side="D", src=["airbnb"])

# ------------------------------------------------------------------ health
A("npscope", "health", "Let nurse practitioners practice on their own", "heart",
  "Nurse practitioners can see patients and prescribe without a doctor's sign-off, which matters most where there's no doctor nearby.",
  "bill ballot", fx={"serv": 0.5}, b={"rural": 4, "seniors": 2, "families": 1, "liberty": 2, "business": -2}, side="both", vadj=-8,
  skip=L["np_full"], src=["npscope"])

A("insulin", "health", "Cap insulin at $35 a month", "heart",
  "No one with state-regulated insurance pays more than $35 a month for insulin.",
  "bill ballot", fx={"cost": -0.05}, b={"seniors": 3, "families": 3, "city": 1, "business": -3, "liberty": -1}, side="both",
  src=["insulin"])

A("rxbc", "health", "Pharmacists can prescribe birth control", "heart",
  "Skip the doctor's visit: a pharmacist can prescribe the pill after a short screening.",
  "bill ballot", fx={"free": 1}, b={"city": 2, "families": 2, "liberty": 2, "rural": -2, "seniors": -1}, side="both",
  skip=L["rx_bc"], src=["contraception"])

A("conrepeal", "health", "Repeal certificate-of-need rules", "stamp",
  "Today a hospital or clinic needs the state's permission, and often its rivals' blessing, to open or expand. End that.",
  "bill ballot", fx={"free": 1, "serv": 0.3}, b={"liberty": 3, "business": 2, "rural": 1, "unions": -1, "seniors": -1}, side="both", vadj=-6,
  only=L["con_have"],
  rip=[R(6, 2, "New clinics and surgery centers open", "Places that couldn't get permission before open where patients are.",
         fx={"serv": 0.6, "cost": -0.1}, src=["con"])],
  src=["con", "con_states"])

# ------------------------------------------------------------------ justice and safety
A("bail", "justice", "End cash bail for most charges", "scales",
  "Judges decide who's dangerous; nobody sits in jail for weeks just because they can't pay.",
  "bill ballot", fx={"rb": 0.1, "free": 1}, b={"city": 3, "families": 2, "liberty": 3, "suburb": -3, "seniors": -3, "rural": -2},
  side="D", skip="IL NJ",
  rip=[R(3, 2, "Every rearrest becomes a headline",
         "New Jersey's jail population fell by more than 40% and new charges on release rose only slightly, but each case of someone rearrested makes the evening news.",
         b={"suburb": -1, "seniors": -1}, src=["bail"])],
  src=["bail"])

A("decrim", "justice", "Decriminalize drug possession", "scales",
  "Possession of small amounts becomes a ticket, with the savings going to treatment.",
  "bill ballot", fx={"free": 2, "safe": 0.5}, b={"liberty": 4, "city": 1, "suburb": -4, "seniors": -3, "rural": -3, "families": -1},
  side="D", skip="OR",
  rip=[R(4, 2, "Public drug use becomes the story", "Treatment money is slow to arrive, and open drug use spreads downtown.",
         fx={"safe": 0.5}, b={"suburb": -2, "city": -2, "seniors": -1}),
       R(8, 3, "Lawmakers recriminalize it", "Oregon passed decriminalization in 2020 and reversed it in 2024.",
         fx={"free": -2}, b={"liberty": -2}, src=["decrim"])],
  src=["decrim"])

A("permitless", "justice", "Permitless carry", "fight",
  "Any adult who can legally own a handgun can carry it without a permit or class.",
  "bill ballot", fx={"free": 2}, b={"rural": 5, "liberty": 4, "business": 1, "suburb": -3, "city": -4, "families": -1, "seniors": -1},
  side="R", skip=L["permitless"], src=["permitless", "permitless_evidence"])

A("speedcam", "justice", "Allow speed cameras", "road",
  "Cities can put automated speed cameras in school zones and work zones.",
  "bill ballot", fx={"safe": -0.2, "rb": 0.1, "free": -1}, b={"suburb": 2, "seniors": 2, "families": 1, "rural": -3, "liberty": -3},
  side="both", src=["speedcam"])

# ------------------------------------------------------------------ schools
A("reading", "schools", "Teach reading the Mississippi way", "book",
  "Phonics-based reading lessons, coaches in struggling schools, and extra help before third grade.",
  "bill order ballot", fx={"serv": 0.5, "rb": -0.1}, b={"families": 3, "suburb": 2, "seniors": 1, "unions": -1}, side="both",
  rip=[R(8, 3, "Fourth-grade reading scores climb",
         "It takes years, but the kids who learned to read early start showing up in the national tests.",
         fx={"serv": 0.6, "inc": 0.1}, b={"families": 1, "suburb": 1}, src=["reading"])],
  src=["reading"])

A("phones", "schools", "Ban phones in class, bell to bell", "book",
  "Students lock their phones away for the school day. Teachers cheer; some parents push back because they want to reach their kids.",
  "bill order ballot", b={"suburb": 2, "seniors": 2, "unions": 1, "families": -2, "city": -1, "liberty": -2}, side="both",
  src=["phones", "phones_study"])

A("openenroll", "schools", "Let kids enroll in any district with room", "door",
  "A family can send a child to any public school in the state that has an open seat.",
  "bill ballot", fx={"free": 1, "serv": 0.2}, b={"families": 3, "city": 2, "liberty": 2, "suburb": -3, "unions": -1}, side="both",
  src=["openenroll"])

# ------------------------------------------------------------------ energy
A("rps", "energy", "Raise the clean-energy mandate", "lantern",
  "Utilities have to get a much bigger share of their power from wind and solar.",
  "bill ballot", fx={"cost": 0.3, "free": -0.5}, b={"city": 3, "unions": 1, "families": 1, "seniors": -2, "rural": -2, "business": -2, "liberty": -2},
  side="D",
  rip=[R(6, 2, "Power bills creep up", "Studies of state mandates find retail power prices rise in the years after.",
         fx={"cost": 0.3}, b={"seniors": -1, "families": -1}, src=["rps"])],
  src=["rps"])

A("nuclear", "energy", "Lift the ban on new nuclear plants", "lantern",
  "{S} restricts building new nuclear plants. Let them be licensed like anything else.",
  "bill ballot", fx={"free": 1}, b={"business": 2, "unions": 2, "liberty": 2, "city": -1}, side="both",
  only=L["nuke_ban"], src=["nuclear"])
