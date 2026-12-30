"""Apply the chosen static academy layout while preserving lesson markup.

Backs up every changed file and records a route/content/control inventory.
Idempotent: marked pages are skipped. Never touches archived copies or docs.
"""
from pathlib import Path
from bs4 import BeautifulSoup
import hashlib
import html
import json
import re
import zipfile

ROOT = Path(__file__).resolve().parents[1]
BACKUP = Path(r"C:\Users\aliem\AppData\Local\Temp\2\opencode\humachlearn-before-academy.zip")
REPORT = ROOT / "docs/academy-migration.json"
MARK = 'data-academy-version="1"'
SUBJECTS = [
    ("python", "Python Programming", "learn/python.html", "14 modules", "Programming foundations"),
    ("analytics", "Data Analytics", "learn/data-analytics.html", "Guided path", "From tables to evidence"),
    ("science", "Data Science", "learn/data-science.html", "Guided path", "Statistics to prediction"),
    ("machine-learning", "Machine Learning", "learn/machine-learning.html", "Guided path", "Models you can explain"),
]
IMAGES = json.loads((ROOT / "scripts/academy-images.json").read_text(encoding="utf-8"))
MARK_SVG = (
    '<svg viewBox="0 0 64 64" aria-hidden="true">'
    '<rect x="1.5" y="1.5" width="61" height="61" rx="14" fill="#f4f1ea" stroke="#17150f" stroke-width="3"/>'
    '<rect x="11.5" y="12.5" width="15" height="39" rx="7.5" fill="none" stroke="#17150f" stroke-width="5.6"/>'
    '<rect x="37.5" y="12.5" width="15" height="39" rx="7.5" fill="none" stroke="#1e3a32" stroke-width="5.6"/>'
    '<rect x="19.5" y="28.2" width="25" height="7.6" rx="3.8" fill="#f0532b" stroke="#f4f1ea" stroke-width="2.4"/>'
    '</svg>'
)
MARK_HTML = f'<span class="academy-mark" aria-hidden="true">{MARK_SVG}</span>'


def fragment(s):
    return BeautifulSoup(s, "html.parser")


def inventory(text):
    soup = fragment(text)
    main = soup.find("main")
    if not main:
        return None
    return {
        "words": main.get_text(" ", strip=True),
        "ids": sorted(t["id"] for t in main.select("[id]")),
        "controls": sorted((t.name, t.get("id",""), t.get("name",""), t.get("data-complete-lesson","")) for t in main.select("input,select,textarea,button")),
    }


def header(prefix, current):
    links = []
    for label, folder in [("Learn","learn"),("Explore","explore"),("Reference","reference"),("Lab","labs"),("Projects","projects")]:
        active = ' active' if folder == current else ''
        aria = ' aria-current="page"' if active else ''
        links.append(f'<a class="nav-link{active}"{aria} href="{prefix}{folder}/index.html">{label}</a>')
    return f'''<header class="site-header" data-site-header=""><div class="page-shell topbar">
<a class="brand" href="{prefix}index.html" aria-label="HumachLearn home"><span class="academy-mark">{MARK_SVG}</span><span class="brand-word">HumachLearn</span></a>
<nav aria-label="Primary navigation" class="main-nav">{"".join(links)}</nav>
<div class="header-actions"><button class="header-search" data-command-palette="" type="button" aria-label="Search HumachLearn">⌕</button>
<details class="academy-settings"><summary aria-label="Theme settings">◐</summary><div class="theme-picker" aria-label="Theme">
<button type="button" aria-label="Use light theme" data-theme-choice="light">☀</button><button type="button" aria-label="Use dark theme" data-theme-choice="dark">☾</button><button type="button" aria-label="Follow system theme" data-theme-choice="system">◐</button></div></details>
<a class="header-start" href="{prefix}learn/index.html">Start learning</a></div></div></header>'''


def school_cards():
    return ''.join(f'''<a class="academy-school" href="{href}"><img src="assets/images/academy/{IMAGES["school_images"][key]}.webp" alt="{name} workspace" width="600" height="400" loading="lazy"/><span><strong>{name}</strong><small>{desc} ↗</small></span></a>''' for key,name,href,_,desc in SUBJECTS)


def photo_card(card, filename, prefix=""):
    if card.select_one(".academy-card-image"): return
    image = fragment(f'<img class="academy-card-image" src="{prefix}assets/images/academy/{filename}.webp" alt="" width="600" height="400" loading="lazy"/>').img
    card.insert(0, image)


def card_photo(card, mapping, fallback="python"):
    slug = Path(card.get("href", "")).stem
    return mapping.get(slug, fallback)


def homepage(main):
    # Retain actual descriptions, atlas, actions, experiences and projects.
    atlas = main.select_one(".atlas-feature").extract()
    entries = main.select_one(".home-entry-actions").extract()
    resume = main.select_one("[data-home-resume]").extract()
    experience = main.select_one(".experience-grid").extract()
    for card in experience.select(".experience-card"):
        photo_card(card, card_photo(card, IMAGES["experience_images"]))
    projects = main.select_one(".project-grid").extract()
    for card in projects.select(".project-card"):
        photo_card(card, card_photo(card, IMAGES["project_images"]))
    labs = main.select_one(".lab-mini-grid").extract()
    reference = main.select_one(".reference-entry-grid").extract()
    rhythm = main.select_one(".knowledge-rhythm").extract()
    old_route = main.select_one(".home-route")
    route = []
    visuals = ['<span>print("Hello")</span>', '<span>● ─ ● ─ ●</span>', '<span>ŷ = f(x)</span>', '<span>✓</span>']
    for i, li in enumerate(old_route.select("li")):
        a = li.a
        route.append(f'<li><a href="{a["href"]}"><span>0{i+1} · {["LEARN","EXPLORE","EXPERIMENT","APPLY"][i]}</span>{a.decode_contents()}<div class="academy-route-visual" aria-hidden="true">{visuals[i]}</div></a></li>')
    subject_labels = {"python": "Python", "analytics": "Data Analytics", "science": "Data Science", "machine-learning": "Machine Learning"}
    subject_buttons = ''.join(f'<button type="button" data-hero-subject="{key}" aria-pressed="{str(i==0).lower()}">{subject_labels[key]}</button>' for i,(key,name,*_) in enumerate(SUBJECTS))
    result = f'''
<main id="main-content">
<section class="academy-hero" data-academy-hero="" aria-labelledby="home-title">
  <div class="academy-hero-media"><img class="academy-hero-photo" src="assets/images/academy/studio.webp" alt="Hands-on learning and collaborative work at a laptop" width="1800" height="1200" fetchpriority="high"/><canvas class="academy-hero-sketch" aria-hidden="true"></canvas></div>
  <div class="academy-hero-copy">
    <span class="academy-label">CONNECTED LEARNING · 4 PATHS · SELF-PACED</span>
    <h1 id="home-title">Understand<br/>how data<br/><span class="pencil-underline">thinks.</span></h1>
    <p>Programming, analytics, data science and machine learning&mdash;connected as one explorable system. Follow a path, inspect the mechanism, then use the detail when you need it.</p>
    <div class="academy-hero-actions"><a class="academy-button" href="learn/index.html">Browse learning paths</a><a class="academy-button secondary" href="explore/experiences/python-execution.html">Try a first lesson</a></div>
    {resume}
  </div>
  <span class="academy-sketch-tip">↗ MOVE TO REVEAL</span>
  <aside class="academy-now" aria-label="Featured learning path">
    <div class="academy-now-top"><span>NOW EXPLORING · <span data-course-index>01</span> / 04</span><span>SELF-PACED</span></div>
    <h2 data-course-title>Python Programming</h2><a data-course-link href="learn/python.html">Open this learning path ↗</a>
    <div class="academy-reveal-row"><span>Your progress</span><output data-hero-progress>0%</output></div>
    <div class="academy-reveal-meter" role="progressbar" aria-label="Your progress in this learning path" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0"><span></span></div>
    <small class="academy-progress-note" data-hero-progress-note>0 of 171 lessons complete</small>
    <div class="academy-subjects" aria-label="Preview a subject">{subject_buttons}</div>
    <button type="button" class="academy-reveal-button">Reveal photograph</button>
  </aside>
</section>
<section class="academy-section"><div class="page-shell">
  <div class="academy-section-heading"><div><div class="academy-kicker">Chapter 01 · Learning paths</div><h2>Four paths,<br/><span class="pencil-underline">one connected system.</span></h2><p>The guided paths show what to learn next. Follow the core sequence, then open the deeper lesson whenever you need it.</p></div><a class="academy-button secondary" href="courses/index.html">All courses</a></div>
  <div class="academy-school-grid">{school_cards()}</div>
</div></section>
<section class="academy-section academy-forest"><div class="page-shell">
  <div class="academy-section-heading"><div><div class="academy-kicker">Chapter 02 · Interactive concepts</div><h2>Start with concepts<br/><span class="pencil-underline">worth remembering.</span></h2><p>These interactive pages form the learning spine; hundreds of detailed references remain underneath.</p></div><a class="academy-button secondary" href="explore/experiences/index.html">All experiences</a></div>
  {experience}
</div></section>
<section class="academy-section"><div class="page-shell">
  <div class="academy-kicker">Chapter 03 · How it works</div><h2 id="journey-title">See it. Test it.<br/><span class="pencil-underline">Use it.</span></h2><p>Move from a question to a working answer, then go deeper wherever curiosity takes you.</p>
  <ol class="academy-route">{"".join(route)}</ol>
  <div class="academy-stats"><div><strong>4</strong><span>connected learning paths</span></div><div><strong>446</strong><span>detailed course lessons</span></div><div><strong>563</strong><span>deep reference lessons</span></div><div><strong>12</strong><span>applied case studies</span></div></div>
</div></section>
<section class="academy-section academy-forest"><div class="page-shell academy-atlas-grid">
  <div><div class="academy-kicker">Chapter 04 · Explore</div><h2>See what<br/><span class="pencil-underline">connects the ideas.</span></h2><p>A concept makes more sense when you can see what it connects to. Navigate by relationships when you do not know the exact term yet.</p><a class="academy-button secondary" href="explore/atlas.html">Explore the atlas</a></div>
  {atlas}
</div></section>
<section class="academy-section"><div class="page-shell">
  <div class="academy-section-heading"><div><div class="academy-kicker">Chapter 05 · Projects</div><h2>Follow one dataset<br/><span class="pencil-underline">across an entire workflow.</span></h2><p>12 validated Humach case studies reduce context switching and turn concepts into checkable analysis, modelling and decision work.</p></div><a class="academy-button secondary" href="projects/index.html">All projects</a></div>
  {projects}
</div></section>
<section class="academy-section" id="lab-showcase"><div class="page-shell">
  <div class="academy-section-heading"><div><div class="academy-kicker">Chapter 06 · Learning labs</div><h2>Train it, break it,<br/><span class="pencil-underline">validate it.</span></h2><p>Five working playgrounds let you change the problem, algorithm, split or decision threshold while the evidence updates.</p></div><a class="academy-button secondary" href="labs/index.html">Open Lab</a></div>{labs}
</div></section>
<section class="academy-section"><div class="page-shell">
  <div class="academy-kicker">Chapter 07 · Your next step</div><h2>Find your way in.</h2>{entries}
  <details class="academy-method"><summary>The HumachLearn learning rhythm</summary>{rhythm}</details>
</div></section>
<section class="academy-closing" id="about"><div><div class="academy-kicker">Keep learning · Go deeper</div><h2>One question.<br/>A new way<br/>to <span class="pencil-underline">think.</span></h2><p>Move from intuition to visual exploration, implementation and validation. Your next lesson is ready.</p><a class="academy-button" href="learn/index.html">Start learning</a></div>{reference}</section>
</main>'''
    return result


def enhance_main(main, rel, prefix):
    # Photo-led catalog cards on actual destination pages.
    if rel == "learn/index.html":
        listing = main.select_one(".learn-pathway-list")
        if listing:
            listing["id"] = "academy-paths"
            for li, (key, *_) in zip(listing.select(":scope > li"), SUBJECTS):
                li["data-subject"] = key
                photo_card(li.a, IMAGES["school_images"][key], prefix)
            buttons = '<button type="button" data-subject="all" aria-pressed="true">All paths</button>'
            buttons += ''.join(f'<button type="button" data-subject="{key}" aria-pressed="false">{name}</button>' for key,name,*_ in SUBJECTS)
            listing.insert_before(fragment(f'<div class="academy-filter" data-academy-filter="academy-paths" aria-label="Filter learning paths">{buttons}<span class="academy-filter-status" role="status">Showing 4 of 4 learning paths</span></div>'))
    if rel in ("courses/index.html","projects/index.html","explore/index.html","explore/experiences/index.html"):
        selectors = ".course-card" if rel.startswith("courses") else ".project-card" if rel.startswith("projects") else ".experience-card"
        for i, card in enumerate(main.select(selectors)):
            if rel.startswith("courses"):
                filename = IMAGES["school_images"][SUBJECTS[i%4][0]]
            elif rel.startswith("projects"):
                filename = card_photo(card, IMAGES["project_images"], "analytics")
            else:
                filename = card_photo(card, IMAGES["experience_images"])
            photo_card(card, filename, prefix)
    # Course/detail hero: title and real curriculum introduction beside a photo.
    is_path = rel.startswith("learn/") and rel != "learn/index.html"
    is_course = bool(main.select_one(".course-landing-hero"))
    if is_path or rel == "about/index.html":
        hero = main.select_one("section")
        if hero and hero.h1:
            key = next((key for key, _, href, *_ in SUBJECTS if href == rel), "studio")
            copy = fragment('<div class="academy-detail-copy"></div>').div
            for child in list(hero.contents):
                copy.append(child.extract())
            hero.append(copy)
            hero["class"] = hero.get("class", []) + ["academy-detail-heading"]
            hero.append(fragment(f'<img class="academy-detail-image" src="{prefix}assets/images/academy/{key}.webp" alt="Hands-on learning workspace" width="900" height="600"/>'))
    if is_course:
        hero = main.select_one(".course-landing-hero")
        copy = hero.find("div", recursive=False)
        if copy:
            key = next((k for k in ("python","analytics","science","machine-learning") if k in rel), "studio")
            copy.append(fragment(f'<img class="academy-detail-image" src="{prefix}assets/images/academy/{key}.webp" alt="Course workspace" width="900" height="600"/>'))
    if rel.startswith("projects/"):
        slug = Path(rel).stem
        if slug in IMAGES["project_images"]:
            hero = main.select_one(".project-hero")
            if hero and not hero.select_one(".project-detail-image"):
                hero.append(fragment(f'<img class="academy-detail-image project-detail-image" src="{prefix}assets/images/academy/{IMAGES["project_images"][slug]}.webp" alt="Project preview" width="1200" height="800" loading="lazy"/>'))
    return str(main)


def run():
    files = [p for p in ROOT.rglob("*.html") if not any(x in p.parts for x in ("node_modules","docs",".superpowers",".git"))]
    changes = []
    for p in files:
        text = p.read_text(encoding="utf-8")
        if MARK in text or "assets/css/humachlearn.css" not in text: continue
        rel = p.relative_to(ROOT).as_posix()
        prefix = "../" * (len(p.relative_to(ROOT).parts)-1)
        before = inventory(text)
        if before is None: continue
        family = rel.split("/")[0]
        current = {"courses":"learn","learning-hub":"reference","models":"reference","resources":"reference"}.get(family, family)
        text = re.sub(r'<header\b[^>]*class="site-header"[\s\S]*?</header>', lambda _: header(prefix,current), text, count=1)
        text = re.sub(r"<body([^>]*)>", lambda m: f'<body{m[1]} {MARK} data-academy-family="{family}"'+(' class="academy-home"' if rel=="index.html" else '')+'>', text, count=1)
        text = text.replace("</head>", f'<link rel="stylesheet" href="{prefix}assets/css/academy.css"/></head>',1)
        text = text.replace("</body>", f'<script src="{prefix}assets/js/academy.js"></script></body>',1)
        # Keep footer contents and links; align the brand lockup with the header mark.
        footer_match = re.search(r'<footer\b[\s\S]*?</footer>',text)
        if footer_match:
            footer = footer_match[0]
            footer = re.sub(r'<span[^>]*class="brand-mark"[^>]*>\s*<img[^>]*>\s*</span>', MARK_HTML, footer, flags=re.S)
            text = text[:footer_match.start()]+footer+text[footer_match.end():]
        main_match = re.search(r"<main\b[\s\S]*?</main>",text)
        if main_match:
            main = fragment(main_match[0]).main
            if rel == "index.html":
                new_main = homepage(main)
            elif rel in ("learn/index.html","courses/index.html","projects/index.html","explore/index.html","explore/experiences/index.html","about/index.html") or rel.startswith("learn/") or main.select_one(".course-landing-hero"):
                new_main = enhance_main(main,rel,prefix)
            else:
                new_main = main_match[0]
            text = text[:main_match.start()]+new_main+text[main_match.end():]
        after = inventory(text)
        if rel != "index.html":
            assert all(i in after["ids"] for i in before["ids"]), f"Lost ID: {rel}"
            assert before["controls"] == after["controls"] or rel=="learn/index.html", f"Changed controls: {rel}"
            # Every old main text fragment must remain in sequence, except new filter labels.
            if rel != "learn/index.html":
                assert before["words"] == after["words"], f"Changed content: {rel}"
        changes.append((p,text,before,after))
    if not changes:
        print("No unmigrated pages found.")
        return
    if BACKUP.exists():
        raise RuntimeError(f"Refusing to overwrite backup {BACKUP}")
    with zipfile.ZipFile(BACKUP,"w",zipfile.ZIP_DEFLATED) as archive:
        for p,*_ in changes: archive.write(p,p.relative_to(ROOT))
        archive.write(ROOT/"assets/css/humachlearn.css","assets/css/humachlearn.css")
    report = []
    for p,text,before,after in changes:
        p.write_text(text,encoding="utf-8")
        report.append({"page":p.relative_to(ROOT).as_posix(),"main_text_preserved":before["words"]==after["words"],"controls_before":len(before["controls"]),"controls_after":len(after["controls"]),"ids_preserved":set(before["ids"])<=set(after["ids"])})
    REPORT.write_text(json.dumps({"backup":str(BACKUP),"pages":report},indent=2)+"\n",encoding="utf-8")
    print(f"Migrated {len(changes)} pages. Backup: {BACKUP}")
    print("All non-homepage lesson text and controls verified before writing; path filter adds controls.")


if __name__ == "__main__":
    run()
