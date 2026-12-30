"""Draws the fixed pictures: header, buttons, project cards, skills, journey and footer.

Run it after changing any words below:  pip install fonttools brotli && python scripts/art.py
"""
import random

from fontTools.ttLib import TTFont

from kit import ASSETS, EDGE, GOLD, IVORY, NIGHT, PANEL, ground, icon, line, ridge, svg, text

FONTS = {k: TTFont(ASSETS / "fonts" / f"{k}.woff2") for k in ("display", "text")}


def width(words, size, font="text"):
    f = FONTS[font]
    cmap, hmtx = f.getBestCmap(), f["hmtx"]
    return sum(hmtx[cmap[ord(c)]][0] for c in words) * size / f["head"].unitsPerEm


def wrap(words, size, room):
    lines, now = [], ""
    for w in words.split():
        if now and width(f"{now} {w}", size) > room:
            lines.append(now)
            now = w
        else:
            now = f"{now} {w}".strip()
    return lines + [now]


# ---------------------------------------------------------------- header

ROLES = ["Software Engineer", "AI Engineer", "Generative AI Developer", "Backend Developer",
         "Machine Learning Enthusiast", "Healthcare Technology Innovator"]


def typing(x, y, size, clip):
    """Types each role, holds it, wipes it. Every key frame lands on a real letter edge."""
    slot = 3.4
    total = slot * len(ROLES)
    out, caret = "", []
    for i, role in enumerate(ROLES):
        start = i * slot
        keys = [(start + 0.2 + n * 0.045, width(role[:n], size)) for n in range(len(role) + 1)]
        keys += [(start + 2.75 + n * 0.018, width(role[: len(role) - n], size)) for n in range(1, len(role) + 1)]
        caret += keys
        keys = ([(0, 0)] if keys[0][0] > 0 else []) + keys
        times = ";".join(f"{t / total:.5f}" for t, _ in keys)
        out += (f'<clipPath id="{clip}{i}"><rect x="{x}" y="{y - size}" height="{size * 1.4}" width="0">'
                f'<animate attributeName="width" dur="{total}s" repeatCount="indefinite" calcMode="discrete" keyTimes="{times}" values="{";".join(f"{v:.1f}" for _, v in keys)}"/></rect></clipPath>'
                + text(x, y, role, size, "typed", extra=f'clip-path="url(#{clip}{i})"'))
    caret = [(0, 0)] + caret
    times = ";".join(f"{t / total:.5f}" for t, _ in caret)
    out += (f'<rect class="typed" x="{x + 4}" y="{y - size * 0.82}" width="2.5" height="{size}" fill="{GOLD}">'
            f'<animate attributeName="x" dur="{total}s" repeatCount="indefinite" calcMode="discrete" keyTimes="{times}" values="{";".join(f"{x + 4 + v:.1f}" for _, v in caret)}"/></rect>')
    return out + text(x, y, ROLES[0], size, "still")


def header(name, w, h, far, main, near, left, lines, clip):
    rng = random.Random(7)
    stars = "".join(
        f'<circle cx="{rng.uniform(0, w):.0f}" cy="{rng.uniform(6, h * 0.5):.0f}" r="{rng.choice([0.6, 0.8, 1.2])}" fill="{IVORY}" opacity="{rng.uniform(0.25, 0.8):.2f}"/>'
        for _ in range(w // 14))
    far, main, near = ridge(far, 0.32, 3), ridge(main, 0.42, 11, 4), ridge(near, 0.2, 5)
    body = f"""<defs>
<linearGradient id="sky" x2="0" y2="1"><stop stop-color="{NIGHT}"/><stop offset=".62" stop-color="#17235a"/><stop offset="1" stop-color="#5a1a45"/></linearGradient>
<linearGradient id="rock" x2="0" y2="1"><stop stop-color="#22357c"/><stop offset=".75" stop-color="#0d1436"/></linearGradient>
<clipPath id="card"><rect width="{w}" height="{h}" rx="10"/></clipPath></defs>
<g clip-path="url(#card)"><rect width="{w}" height="{h}" fill="url(#sky)"/>{stars}
<path d="{ground(far, h)}" fill="#1b2963"/>
<path d="{ground(main, h)}" fill="url(#rock)"/>
<path class="draw" pathLength="1" d="{line(main)}" fill="none" stroke="{GOLD}" stroke-width="1.8" stroke-linejoin="round"/>
<path d="{ground(near, h)}" fill="{NIGHT}"/></g>"""
    kicker, big, role = lines
    body += text(left, kicker[0], "From Chitral, Pakistan", kicker[1], "b g")
    body += text(left - big[1] * 0.03, big[0], "RAMIZ RAJA", big[1], "d")
    body += typing(left, role[0], role[1], clip)
    svg(name, w, h, body, "Ramiz Raja, software engineer, from Chitral, Pakistan", frame=False)


header("header", 840, 300,
       [(-10, 215), (90, 176), (190, 204), (330, 150), (430, 176), (560, 96), (690, 130), (850, 90)],
       [(-10, 276), (200, 268), (370, 262), (468, 222), (512, 170), (548, 176), (628, 40), (672, 112), (722, 74), (786, 160), (850, 132)],
       [(-10, 292), (240, 284), (470, 288), (640, 266), (850, 282)],
       44, [(92, 17), (184, 112), (228, 25)], "w")
header("header-narrow", 400, 340,
       [(-10, 130), (70, 92), (150, 112), (240, 60), (330, 84), (410, 58)],
       [(-10, 176), (80, 150), (150, 158), (258, 34), (306, 92), (340, 74), (410, 140)],
       [(-10, 196), (120, 176), (260, 192), (410, 172)],
       24, [(226, 16), (296, 85), (326, 21)], "n")

# ---------------------------------------------------------------- buttons


def button(name, label, w, solid=False, logo=None):
    fill, ink = (GOLD, NIGHT) if solid else (PANEL, IVORY)
    size, h = 16, 46
    inner = width(label, size) * 1.04 + (28 if logo else 0)
    x = (w - inner) / 2
    body = f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="6" fill="{fill}" stroke="{GOLD if solid else EDGE}" stroke-width="1.5"/>'
    if logo == "mail":
        body += f'<g fill="none" stroke="{GOLD}" stroke-width="1.8" stroke-linejoin="round"><rect x="{x}" y="16" width="19" height="14" rx="1.5"/><path d="M{x} 17.5l9.5 7 9.5-7"/></g>'
    elif logo:
        body += icon(logo, x, 14, 18, ink if solid else GOLD)
    body += text(x + (28 if logo else 0), 28.5, label, size, "b", extra=f'style="fill:{ink}"')
    svg(name, w, h, body, label, frame=False)


button("btn-portfolio", "See my portfolio", 190, solid=True)
button("btn-linkedin", "LinkedIn", 150, logo="linkedin")
button("btn-email", "Email", 130, logo="mail")
button("btn-cv", "Download CV", 160)

# ---------------------------------------------------------------- project cards

PICTURES = {
    "claim": '<path d="M8 4h22l10 10v30H8z"/><path d="M30 4v10h10M15 21h18M15 28h10"/><path d="M27 37l5 5 10-12" stroke="#f7c744" stroke-width="3"/>',
    "chat": '<path d="M4 7h34v24H20l-9 8v-8H4z"/><path d="M12 16h18M12 23h11" stroke="#f7c744"/><path d="M42 17h3v23h-5v6l-7-6H22"/>',
    "letter": '<path d="M4 12h40v28H4z"/><path d="M4 13l20 15 20-15"/><circle cx="38" cy="37" r="9" fill="#0b1130" stroke="#f7c744"/><path d="M34 37l3 3 5-6" stroke="#f7c744"/>',
    "codes": '<path d="M4 24h11M15 24l9-14h7M15 24h16M15 24l9 14h7"/><g stroke="#f7c744"><path d="M32 5h12v10H32zM32 19h12v10H32zM32 33h12v10H32z"/></g>',
}


def card(name, picture, title, words, tech, w=412, h=212):
    body = f'<g transform="translate(24 24)" fill="none" stroke="{IVORY}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round">{PICTURES[picture]}</g>'
    body += "".join(text(92, 44 + i * 27, t, 25, "d") for i, t in enumerate(title))
    lines = wrap(words, 15.5, w - 50)
    assert len(lines) <= 4, (name, lines)
    body += "".join(text(24, 104 + i * 22, t, 15.5, "", extra='opacity=".9"') for i, t in enumerate(lines))
    assert width(tech, 14.5) < w - 48, name
    body += text(24, h - 22, tech, 14.5, "g b")
    svg(name, w, h, body, " ".join(title))


card("project-appeals", "claim", ["AI-Powered Appeal", "Management System"],
     "Reads a denied healthcare claim, classifies the reason, drafts the appeal and automates the steps to submit it.",
     "Generative AI, NLP, workflow automation")
card("project-hr", "chat", ["HR Assistant", "Chatbot"],
     "Answers employee questions from the company handbook, so every reply is grounded in real policy instead of guesswork.",
     "RAG, text embeddings, semantic search")
card("project-letters", "letter", ["Letters QA", "Automation"],
     "Processes documents, checks each letter against its rules, and reports the results on a schedule.",
     "Document processing, validation, reporting")
card("project-icd", "codes", ["ICD Diagnosis", "Recommendations"],
     "Suggests diagnosis codes from what the clinician wrote, and filters them to the ones that fit the patient's context.",
     "Python, NLP, machine learning")

# ---------------------------------------------------------------- skills

SKILLS = [
    ("Languages", "", [("python", "Python"), ("javascript", "JavaScript"), ("typescript", "TypeScript"), (None, "SQL")]),
    ("AI and machine learning", "Machine learning, deep learning, generative AI, LLMs, RAG, AI agents, prompt engineering",
     [("langchain", "LangChain"), ("scikitlearn", "scikit-learn"), ("tensorflow", "TensorFlow")]),
    ("Backend", "", [("fastapi", "FastAPI"), ("flask", "Flask"), (None, "REST APIs")]),
    ("Frontend and mobile", "", [("react", "React"), ("react", "React Native"), ("html5", "HTML5"), ("css3", "CSS3")]),
    ("Databases", "", [("microsoftsqlserver", "SQL Server"), ("mysql", "MySQL"), ("postgresql", "PostgreSQL")]),
    ("Tools", "", [("git", "Git"), ("github", "GitHub"), ("docker", "Docker"), ("azuredevops", "Azure DevOps")]),
]


def skills(name, w, narrow):
    left, start = (22, 22) if narrow else (30, 270)
    y, body = (14 if narrow else 12), ""
    for n, (group, note, items) in enumerate(SKILLS):
        if n:
            body += f'<path d="M{left} {y}H{w - left}" stroke="{EDGE}"/>'
        y += 34 if not narrow else 30
        body += text(left, y, group, 21 if narrow else 22, "d g")
        if narrow:
            y += 32
        x = start
        for logo, label in items:
            room = width(label, 16) * 1.02 + (27 if logo else 0)
            if x + room > w - left:
                x, y = start, y + 34
            if logo:
                body += icon(logo, x, y - 14.5, 18)
            body += text(x + (27 if logo else 0), y, label, 16)
            x += room + (22 if narrow else 28)
        for part in wrap(note, 15, w - start - left) if note else []:
            y += 26
            body += text(start, y, part, 15, "m")
        y += 22 if not narrow else 20
    svg(name, w, y + (10 if narrow else 8), body, "Technologies I work with")


skills("skills", 840, False)
skills("skills-narrow", 400, True)

# ---------------------------------------------------------------- journey

CAMPS = [("Feb 2021", ["BS Computer Science"], "SZABIST University"),
         ("Dec 2024", ["React Native Intern"], "Predictive Analytics Lab"),
         ("Aug 2025", ["Junior Software Engineer"], "CareCloud"),
         ("May 2026", ["Software Engineer"], "CareCloud, today")]


def journey():
    w, h = 840, 330
    at = [(96, 262), (292, 214), (494, 158), (690, 84)]
    path = ridge([(0, 284), at[0], (190, 256), at[1], (380, 226), at[2], (590, 168), at[3]], 0.2, 4, 3)
    ahead = ridge([at[3], (752, 58), (790, 70), (840, 30)], 0.2, 2, 3)
    body = f'<clipPath id="c"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="9"/></clipPath><g clip-path="url(#c)"><path d="{ground(path + ahead[1:], h)}" fill="#131d4a"/>'
    body += f'<path class="draw" pathLength="1" d="{line(path)}" fill="none" stroke="{GOLD}" stroke-width="2.4" stroke-linejoin="round"/>'
    body += f'<path d="{line(ahead)}" fill="none" stroke="{GOLD}" stroke-width="2" stroke-dasharray="3 6" stroke-linejoin="round"/></g>'
    for i, ((x, y), (date, what, where)) in enumerate(zip(at, CAMPS)):
        last = i == len(CAMPS) - 1
        body += f'<circle cx="{x}" cy="{y}" r="{8 if last else 6}" fill="{GOLD if last else PANEL}" stroke="{GOLD}" stroke-width="2.4"/>'
        # Words sit in the open sky above each camp; the last one hangs below the summit it belongs to.
        top = y + 58 if last else y - 78
        left = 24 if i == 0 else x if last else x - 74
        body += text(left, top, date, 15, "g b") + text(left, top + 24, what[0], 21, "d") + text(left, top + 45, where, 15, "m")
    svg("journey", w, h, body, "Education and experience")


def journey_narrow():
    w, gap = 400, 88
    top = 40
    h = top + gap * len(CAMPS) - 14
    body = f'<path class="draw" pathLength="1" d="M34 {h - 44}V{top}" stroke="{GOLD}" stroke-width="2.4"/><path d="M34 {top}V8" stroke="{GOLD}" stroke-width="2" stroke-dasharray="3 6"/>'
    for i, (date, what, where) in enumerate(reversed(CAMPS)):
        y = top + i * gap
        body += f'<circle cx="34" cy="{y}" r="{8 if i == 0 else 6}" fill="{GOLD if i == 0 else PANEL}" stroke="{GOLD}" stroke-width="2.4"/>'
        body += text(62, y + 5, date, 15, "g b") + text(62, y + 30, what[0], 23, "d") + text(62, y + 51, where, 15.5, "m")
    svg("journey-narrow", w, h, body, "Education and experience")


journey()
journey_narrow()

# ---------------------------------------------------------------- footer

for name, w in (("footer", 840), ("footer-narrow", 400)):
    k = w / 840
    r = ridge([(x * k, y) for x, y in [(0, 60), (130, 44), (260, 54), (420, 14), (520, 40), (600, 30), (720, 52), (840, 46)]], 0.3, 9, 4)
    svg(name, w, 66, f'<path class="draw" pathLength="1" d="{line(r)}" fill="none" stroke="{GOLD}" stroke-width="1.8" stroke-linejoin="round"/>', "The mountains of Chitral", frame=False)

print("drawn")
