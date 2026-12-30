"""SEO and social-metadata pass for HumachLearn.

Idempotent. Run from anywhere:

    python scripts/seo.py

For every regular page it:
- normalises titles (unique, descriptive, <= 65 chars where possible) and meta
  descriptions (unique, 70-165 chars), using page family, course, topic and
  section context so no invented copy is needed;
- writes canonical, Open Graph and Twitter Card tags, theme-color, favicon and
  apple-touch-icon links, and a JSON-LD graph (WebSite, organisation, page /
  learning resource / course, breadcrumb trail);
- adds intrinsic width/height to images that lack them;
- marks 404.html and the legacy redirect stubs noindex (stubs keep an absolute
  canonical pointing at their destination);
- regenerates robots.txt and sitemap.xml.
"""
from __future__ import annotations

import html
import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from urllib.parse import urljoin, urlparse

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://learn.humachlab.com"
SITE_HOST = urlparse(SITE).netloc
SUFFIX = " \u2014 HumachLearn"
OG_IMAGE = f"{SITE}/assets/images/og-cover.png"
APPLE_ICON = f"{SITE}/assets/icons/apple-touch-icon.png"
SITE_DESC = (
    "Connected interactive learning for programming, data analytics, data science "
    "and machine learning."
)
GENERIC_TAIL = (
    "Interactive lessons, visual labs and a connected reference from HumachLearn."
)
SKIP_PARTS = {"node_modules", "docs", ".superpowers", ".git", ".idea"}

COURSES = {
    "data-analytics": "Data Analytics",
    "data-science": "Data Science",
    "machine-learning": "Machine Learning",
    "python-programming": "Python Programming",
}
COURSE_HUB = {
    slug: f"{SITE}/courses/{slug}/" for slug in COURSES
}

# Shorter title labels for a handful of long leaf names (keeps titles <= 65 chars).
LEAF_OVERRIDES = {
    "Descriptive Diagnostic Predictive and Prescriptive Analytics": "Four Types of Analytics",
    "Conditional Aggregation with SUMIFS COUNTIFS and AVERAGEIFS": "SUMIFS, COUNTIFS & AVERAGEIFS",
    "Conditional aggregation with SUMIFS, COUNTIFS and AVERAGEIFS": "Excel SUMIFS, COUNTIFS & AVERAGEIFS",
    "Text Cleaning with Trim Clean Textsplit and Substitute": "TRIM, CLEAN & TEXTSPLIT",
    "Text cleaning with TRIM, CLEAN, TEXTSPLIT and SUBSTITUTE": "Excel Text Cleaning: TRIM & TEXTSPLIT",
    "Compare model performance across imputation strategies": "Comparing Imputation Strategies",
    "Code \u2194 Visualisation \u2014 Reusable Python Functions": "Code \u2194 Visualisation",
}

# Compact topic labels used only when a disambiguating title would exceed ~65 chars.
TOPIC_TITLES = {
    "Analytics, Data Science & AI Landscape": "Analytics & AI Landscape",
    "Common Data Science & ML Tasks": "Common ML Tasks",
    "Cross-Validation & Data Splitting": "CV & Data Splitting",
    "Data Leakage & Experimental Integrity": "Data Leakage & Integrity",
    "Calibration, Thresholds & Decision Costs": "Calibration & Decision Costs",
    "Calibration & Decision Thresholds": "Calibration & Thresholds",
    "Explainability & Model Interpretation": "Explainability",
    "Deployment, Drift & Monitoring": "Deployment & Monitoring",
    "Missing Data: Time Series & Diagnostics": "Missing Data Diagnostics",
    "Regularisation & Early Stopping": "Regularisation & Early Stopping",
}

TITLE_OVERRIDES = {
    "about/index.html": "About HumachLearn & Emran Ali",
    "learn/index.html": "Guided Learning Paths \u2014 HumachLearn",
    "labs/index.html": "Interactive Labs & Playgrounds \u2014 HumachLearn",
    "models/index.html": "Model Directory \u2014 HumachLearn",
    "reference/index.html": "Reference \u2014 Learning Hub & Model Library \u2014 HumachLearn",
    "resources/brand-system.html": "Brand System \u2014 Linked H Mark \u2014 HumachLearn",
    "labs/clustering.html": "Clustering Playground \u2014 Concept Guide \u2014 HumachLearn",
    "labs/clustering-playground.html": "Clustering Playground \u2014 Step-by-Step Lab \u2014 HumachLearn",
    "labs/regression.html": "Regression Playground \u2014 Concept Guide \u2014 HumachLearn",
    "labs/regression-playground.html": "Regression Playground \u2014 Step-by-Step Lab \u2014 HumachLearn",
}

TITLE_BLOCKLIST_ENDINGS = {"learning path", "practice"}

# Curated, factual descriptions for hub and landing pages whose authored
# description was a short placeholder (keeps every description 70-165 chars).
DESCRIPTION_OVERRIDES = {
    "about/index.html": (
        "About HumachLearn and its creator, Emran Ali: an independent learning environment "
        "connecting guided paths, deep reference, interactive labs and case studies."
    ),
    "explore/index.html": (
        "Explore HumachLearn: flagship experiences that make concepts visible, the Concept Atlas, "
        "side-by-side model comparisons and the Model Visualiser."
    ),
    "explore/atlas.html": (
        "Use the HumachLearn Concept Atlas to see how ideas connect: search a concept, inspect "
        "prerequisite links and jump to lessons, simulations and reference."
    ),
    "explore/compare.html": (
        "Compare two machine-learning models side by side on HumachLearn: mechanism, task, "
        "strengths, limitations and practical guidance held against the same question."
    ),
    "explore/experiences/index.html": (
        "Flagship experiences that make difficult concepts visible: start with intuition, "
        "manipulate the mechanism, open technical detail and jump into the reference."
    ),
    "labs/index.html": (
        "HumachLearn Lab: working playgrounds for algorithms and evaluation, concept-specific "
        "challenges for retrieval practice, debugging exercises and case studies."
    ),
    "labs/challenges/index.html": (
        "Practise the idea you just learned with 36 concept-specific HumachLearn challenges, each "
        "routed to a specific concept with quick feedback."
    ),
    "projects/index.html": (
        "Applied HumachLearn case studies with miniature datasets, validated analytical tasks and "
        "portable submission reports for analytics and ML practice."
    ),
    "reference/index.html": (
        "The HumachLearn Reference layer: 563 Learning Hub lessons, a model directory with "
        "simulations, formula and code detail, and curated official documentation."
    ),
    "resources/brand-system.html": (
        "HumachLearn\u2019s visual identity: the Linked H mark, colour and type choices, and "
        "how the same logo is used across the site."
    ),
    "learn/index.html": (
        "Guided HumachLearn learning paths for Python, data analytics, data science and machine "
        "learning, each sequencing the core concepts step by step."
    ),
    "learn/python.html": (
        "Guided Python Programming path: 56 core steps, 171 detailed lessons and 14 modules from "
        "first principles to NumPy, pandas, visualisation and small data projects."
    ),
    "learn/data-analytics.html": (
        "Guided Data Analytics path: 52 core steps, 93 detailed lessons and 13 modules covering "
        "Excel, SQL, pandas, cleaning, EDA, visualisation and reporting."
    ),
    "learn/data-science.html": (
        "Guided Data Science path: 48 core steps, 87 detailed lessons and 12 modules building "
        "statistics, computation and leakage-safe predictive modelling."
    ),
    "learn/machine-learning.html": (
        "Guided Machine Learning path: 52 core steps, 95 detailed lessons and 13 modules on "
        "fitting, generalisation, validation, tuning, calibration and drift."
    ),
    "labs/clustering.html": (
        "Compare centroid-based and density-based clustering on shapes that expose their "
        "assumptions in this interactive HumachLearn playground."
    ),
    "labs/classification.html": (
        "Generate different classification problems, train browser-side algorithms step by step, "
        "and inspect the boundary and decision metrics in this playground."
    ),
    "labs/regression.html": (
        "Fit multiple browser-side regressors to linear, nonlinear, noisy and heteroscedastic "
        "problems and inspect both the fitted function and residual structure."
    ),
    "labs/metrics.html": (
        "Manipulate class separation, prevalence and the decision threshold and see the confusion "
        "matrix and operational metrics respond immediately."
    ),
    "labs/validation.html": (
        "Change the dependency in the data and the split strategy independently; the lab flags "
        "designs that are computationally valid but scientifically unsafe."
    ),
    "labs/model-playground.html": (
        "Choose the kind of problem you want to manipulate: specialised playgrounds for "
        "classification, regression, clustering and dimensionality."
    ),
    "404.html": (
        "The requested HumachLearn page could not be found. Explore courses, interactive labs, "
        "the Learning Hub and the model directory instead."
    ),
}

# First factual summary paragraph from each applied case study.
PROJECT_DESCRIPTIONS = {
    "projects/humach-energy.html": "Use temporal structure, lag reasoning and legal forecasting validation to predict demand without peeking into the future.",
    "projects/humach-finance.html": "Work with rare-event detection, threshold trade-offs and cost-aware evaluation.",
    "projects/humach-graph.html": "Reason about graph structure, node features, message passing and leakage across connected data.",
    "projects/humach-health.html": "Handle missing clinical values, prioritise sensitivity and reason about calibration in a screening setting.",
    "projects/humach-hr.html": "Analyse attrition drivers while separating predictive association from causal or fair employment decisions.",
    "projects/humach-manufacturing.html": "Detect early failure signals from sensors and reason about recall, false alarms and drift.",
    "projects/humach-marketing.html": "Compare channels with cost-aware metrics and avoid confusing volume with efficiency.",
    "projects/humach-mobility.html": "Engineer temporal and weather features and reason about demand patterns without leaking future trip counts.",
    "projects/humach-research.html": "Design participant-safe validation for repeated measurements and recognise subject leakage.",
    "projects/humach-retail.html": "Turn a compact sales table into defensible business evidence with aggregation, grain checks and visual reasoning.",
    "projects/humach-retention.html": "Frame a retention problem, define legal features and reason about validation, calibration and actionable interventions.",
    "projects/humach-vision.html": "Audit image metadata, split integrity and class balance before training a vision model.",
}

CHALLENGE_DESCRIPTION = (
    "{leaf} practice on HumachLearn: commit to an answer, diagnose the rule and get quick "
    "feedback in this short concept checkpoint."
)


# --------------------------------------------------------------------------- #
# Basic parsing helpers
# --------------------------------------------------------------------------- #
def clean_text(fragment: str) -> str:
    text = re.sub(r"<[^>]+>", " ", fragment)
    text = html.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def parse_title(text: str) -> str:
    m = re.search(r"<title[^>]*>(.*?)</title>", text, re.S)
    return html.unescape(m.group(1)).strip() if m else ""


def parse_description(text: str):
    m = re.search(
        r'<meta\b[^>]*\bname="description"[^>]*\bcontent="([^"]*)"', text
    ) or re.search(
        r'<meta\b[^>]*\bcontent="([^"]*)"[^>]*\bname="description"', text
    )
    return html.unescape(m.group(1)) if m else None


def parse_breadcrumb(text: str):
    """Return [(name, href_or_None), ...] from the visible breadcrumb trail."""
    m = re.search(r'<nav[^>]*class="breadcrumbs"[^>]*>(.*?)</nav>', text, re.S)
    if not m:
        return []
    items = []
    for token in re.finditer(r"<(a|span)\b([^>]*)>(.*?)</\1>", m.group(1), re.S):
        tag, attrs, inner = token.groups()
        name = clean_text(inner)
        if not name or name in {"\u203a", ">", "/"}:
            continue
        href = None
        if tag == "a":
            hm = re.search(r'href="([^"]*)"', attrs)
            if hm:
                href = html.unescape(hm.group(1))
        items.append((name, href))
    return items


def parse_eyebrow(text: str) -> str:
    m = re.search(r'<span class="eyebrow"[^>]*>(.*?)</span>', text, re.S)
    return clean_text(m.group(1)) if m else ""


def parse_h1(text: str) -> str:
    m = re.search(r"<h1[^>]*>(.*?)</h1>", text, re.S)
    return clean_text(m.group(1)) if m else ""


def normalize_url(url: str) -> str:
    parsed = urlparse(url)
    path = parsed.path
    if path.endswith("/index.html"):
        path = path[: -len("index.html")]
    elif path == "/index.html":
        path = "/"
    return f"{SITE}{path}" if not parsed.query else f"{SITE}{path}?{parsed.query}"


def canonical_for(rel: str) -> str:
    if rel == "index.html":
        return f"{SITE}/"
    if rel.endswith("/index.html"):
        return f"{SITE}/{rel[:-len('index.html')]}"
    return f"{SITE}/{rel}"


def family_of(rel: str) -> str:
    if rel == "index.html":
        return "home"
    if rel == "404.html":
        return "not_found"
    if rel == "courses/index.html":
        return "courses_hub"
    if re.match(r"courses/[^/]+/index\.html$", rel):
        return "course_index"
    if re.match(r"courses/[^/]+__section-\d+-test\.html$", rel):
        return "section_test"
    if re.match(r"courses/[^/]+__[^/]+\.html$", rel):
        return "course_lesson"
    if rel.startswith("learning-hub/lessons/"):
        return "lh_lesson"
    if rel.startswith("learning-hub/topics/"):
        return "lh_topic"
    if rel == "learning-hub/index.html":
        return "lh_hub"
    if rel == "models/index.html":
        return "models_hub"
    if rel.startswith("models/"):
        return "model"
    if rel == "explore/experiences/index.html":
        return "experiences_hub"
    if rel.startswith("explore/experiences/"):
        return "experience"
    if rel.startswith("labs/challenges/index.html") or rel == "labs/challenges/index.html":
        return "challenges_hub"
    if rel.startswith("labs/challenges/"):
        return "challenge"
    if rel.startswith("labs/"):
        return "lab"
    if rel == "projects/index.html":
        return "projects_hub"
    if rel.startswith("projects/"):
        return "project"
    if rel.startswith("learn/") and rel != "learn/index.html":
        return "learn_path"
    if rel.startswith("about/"):
        return "about"
    if rel.startswith("reference/"):
        return "reference"
    if rel.startswith("resources/"):
        return "resource"
    return "hub"


def course_of(rel: str):
    m = re.match(r"courses/([^/]+?)(?:__|/)", rel)
    slug = m.group(1) if m else None
    return slug if slug in COURSES else None


def topic_of(rel: str, crumbs) -> str:
    if rel.startswith("learning-hub/lessons/") and len(crumbs) >= 2:
        return crumbs[-2][0]
    if rel.startswith("learning-hub/topics/") and crumbs:
        return crumbs[-1][0]
    return ""


def crumb_leaf(crumbs) -> str:
    if not crumbs:
        return ""
    return crumbs[-1][0]


def compact_topic(topic: str) -> str:
    return TOPIC_TITLES.get(topic, topic)


# --------------------------------------------------------------------------- #
# Title generation
# --------------------------------------------------------------------------- #
def base_leaf(rel: str, family: str, title: str, crumbs, h1: str) -> str:
    if family == "section_test":
        # "Name — Section Test" (optionally already disambiguated with "— Course").
        m = re.match(r"^(.*?) \u2014 Section Test(?: \u2014 .*)?$", title)
        return m.group(1) if m else title
    if family in {"course_lesson", "lh_lesson", "lh_topic", "experience", "model", "project", "challenge"}:
        leaf = crumb_leaf(crumbs)
        return LEAF_OVERRIDES.get(leaf, leaf)
    if family == "learn_path":
        return f"{h1} learning path" if h1 else title
    return title[: -len(SUFFIX)] if title.endswith(SUFFIX) else title


def provisional_title(rel, family, leaf, course, topic, section, eyebrow):
    """Return (base_title_without_suffix, leaf)."""
    if rel in TITLE_OVERRIDES:
        full = TITLE_OVERRIDES[rel]
        return (full[: -len(SUFFIX)] if full.endswith(SUFFIX) else full), leaf
    if family == "course_index":
        return f"{COURSES[course]} Course", leaf
    if family == "course_lesson":
        base = leaf
        if len(leaf) < 6:
            base = f"{leaf} \u2014 {COURSES[course]}"
        return base, leaf
    if family == "lh_lesson":
        base = leaf
        if len(leaf) < 6:
            base = f"{leaf} \u2014 {compact_topic(topic)}" if topic else f"{leaf} \u2014 Learning Hub"
        return base, leaf
    if family == "lh_topic":
        return leaf, leaf
    if family == "experience":
        base = leaf
        if len(leaf) < 6:
            base = f"{leaf} \u2014 Interactive Experience"
        return base, leaf
    if family == "model":
        base = leaf
        if len(leaf) < 6:
            base = f"{leaf} \u2014 Model Reference"
        return base, leaf
    if family == "challenge":
        return f"{leaf} practice", leaf
    if family == "section_test":
        return f"{leaf} \u2014 Section Test", leaf
    if family == "project":
        return leaf, leaf
    if family == "learn_path":
        return leaf, leaf
    return leaf, leaf


def build_titles(metas):
    bases = {}
    leaves = {}
    for rel, meta in metas.items():
        base, leaf = provisional_title(
            rel,
            meta["family"],
            meta["leaf"],
            meta["course"],
            meta["topic"],
            meta["section"],
            meta["eyebrow"],
        )
        bases[rel] = base
        leaves[rel] = leaf

    # Iteratively disambiguate duplicates using page context.
    for _ in range(6):
        groups = defaultdict(list)
        for rel, base in bases.items():
            groups[base].append(rel)
        dupes = {k: v for k, v in groups.items() if len(v) > 1}
        if not dupes:
            break
        for base, rels in dupes.items():
            for rel in rels:
                meta = metas[rel]
                fam = meta["family"]
                leaf = leaves[rel]
                topic = compact_topic(meta["topic"]) if meta["topic"] else ""
                course = COURSES.get(meta["course"], "")
                same_course = [
                    o for o in rels
                    if metas[o]["course"] == meta["course"]
                ]
                if fam == "course_lesson":
                    if len(same_course) > 1 and meta["section"]:
                        suffix = meta["section"]
                    else:
                        suffix = course or meta["section"] or "Lesson"
                elif fam == "section_test":
                    suffix = course or "Course"
                elif fam == "lh_lesson":
                    suffix = topic or "Learning Hub"
                elif fam == "lh_topic":
                    suffix = "Learning Hub"
                elif fam == "experience":
                    suffix = "Interactive Experience"
                elif fam == "model":
                    suffix = "Model Reference"
                elif fam == "lab":
                    suffix = "Hands-On Lab"
                elif fam == "challenge":
                    suffix = "Practice Challenge"
                elif fam == "learn_path":
                    suffix = "Guided Path"
                elif fam == "course_index":
                    suffix = "Course"
                elif fam == "lh_hub":
                    suffix = "Learning Hub"
                else:
                    parent = meta["crumbs"][-2][0] if len(meta["crumbs"]) >= 2 else "HumachLearn"
                    suffix = parent
                if fam == "section_test":
                    new_base = f"{leaf} \u2014 Section Test \u2014 {suffix}"
                elif fam == "challenge":
                    new_base = f"{leaf} practice \u2014 {suffix}"
                else:
                    new_base = f"{leaf} \u2014 {suffix}" if not base.endswith(f" \u2014 {suffix}") else f"{base} ({course or meta['section'] or 'Guide'})"
                bases[rel] = new_base

    # Length guard: keep titles <= 65 chars where possible.
    final = {}
    for rel, base in bases.items():
        meta = metas[rel]
        if rel in TITLE_OVERRIDES or meta["family"] in {
            "home", "not_found", "hub", "about", "reference", "resource",
            "course_index", "courses_hub", "lh_hub", "challenges_hub",
            "projects_hub", "learn_path", "lab", "project", "models_hub",
        }:
            if rel in ("index.html", "404.html"):
                title = meta["title"]
            else:
                title = TITLE_OVERRIDES.get(rel, base + SUFFIX)
            final[rel] = title
            continue
        if len(base) + len(SUFFIX) > 65:
            # Try compacting a "leaf — parent" suffix.
            if " \u2014 " in base:
                leaf, parent = base.split(" \u2014 ", 1)
                parent_short = compact_topic(parent)
                if len(leaf) + 3 + len(parent_short) + len(SUFFIX) <= 65:
                    base = f"{leaf} \u2014 {parent_short}"
                if len(base) + len(SUFFIX) > 65:
                    words = parent_short.split()
                    while len(words) > 1 and len(leaf) + 3 + len(" ".join(words)) + len(SUFFIX) > 65:
                        words.pop()
                    parent_short = " ".join(words)
                    base = f"{leaf} \u2014 {parent_short}"
            if len(base) + len(SUFFIX) > 65 and len(base) > 0:
                # Last resort: trim leaf at a word boundary, keep parent context.
                if " \u2014 " in base:
                    leaf, parent = base.split(" \u2014 ", 1)
                    allowed = 65 - len(SUFFIX) - 3 - len(parent)
                    if allowed >= 12 and len(leaf) > allowed:
                        leaf = leaf[:allowed].rsplit(" ", 1)[0].rstrip(" ,;:")
                        base = f"{leaf} \u2014 {parent}"
        final[rel] = base + SUFFIX

    # Guarantee uniqueness even for odd corner cases.
    for _ in range(4):
        groups = defaultdict(list)
        for rel, title in final.items():
            groups[title].append(rel)
        dupes = {k: v for k, v in groups.items() if len(v) > 1}
        if not dupes:
            break
        for title, rels in dupes.items():
            for rel in rels:
                extra = metas[rel]["section"] or metas[rel]["eyebrow"] or metas[rel]["course"] or "Guide"
                if not title.endswith(f"({extra})"):
                    final[rel] = title[:-len(SUFFIX)] + f" ({extra})" + SUFFIX
    return final


# --------------------------------------------------------------------------- #
# Description generation
# --------------------------------------------------------------------------- #
FUNCTION_WORDS = {
    "a", "an", "the", "and", "or", "but", "of", "to", "in", "on", "for",
    "with", "that", "which", "as", "by", "from", "is", "are", "be", "its",
    "their", "this", "these", "those", "into", "than", "then", "when",
}


def soft_cut(desc: str, limit: int) -> str:
    """Cut text cleanly at a word boundary, removing dangling function words."""
    if len(desc) <= limit:
        return desc
    cut = desc[:limit]
    cut = cut.rsplit(" ", 1)[0] if " " in cut else cut
    cut = cut.rstrip(" ,;:\u2014-\u201c\u2018")
    words = cut.split()
    while len(words) > 5 and words[-1].lower().strip("(\u201c\u2018") in FUNCTION_WORDS:
        words.pop()
    cut = " ".join(words)
    # Drop an unbalanced opening quote left at the end.
    if cut.count("\u201c") > cut.count("\u201d") and cut.endswith("\u201c"):
        cut = cut[:-1].rstrip()
    return cut + "\u2026"


def fit_long_description(desc: str, limit: int = 158) -> str:
    desc = desc.strip()
    if len(desc) <= limit:
        return desc
    sentences = re.split(r"(?<=[.!?])\s+", desc)
    out = ""
    for sentence in sentences:
        candidate = (out + " " + sentence).strip()
        if len(candidate) <= limit:
            out = candidate
        else:
            break
    min_complete = min(70, max(40, limit - 25))
    if out and len(out) >= min_complete:
        return out
    # Sentence-only result is too short or absent: take a longer clean prefix.
    return soft_cut(desc, limit - 1)


def expand_short_description(rel: str, desc: str, meta) -> str:
    desc = desc.strip()
    if meta["family"] == "section_test":
        m = re.match(r"Section knowledge check for (.+?)\.?$", desc)
        section_name = m.group(1) if m else meta["leaf"]
        course = COURSES.get(meta["course"], "HumachLearn")
        return (
            f"Check your understanding of {section_name} with this {course} "
            "section knowledge check on HumachLearn."
        )
    marker = f" \u2014 HumachLearn interactive learning."
    if desc.endswith(marker):
        return desc[: -len(marker)] + ". " + GENERIC_TAIL
    if not desc:
        desc = f"{meta['leaf']} on HumachLearn."
    if desc[-1] not in ".!?":
        desc += "."
    return (desc + " " + GENERIC_TAIL).strip()


def descriptor_context(rel: str, meta, tier: int = 0) -> str:
    fam = meta["family"]
    leaf = meta["leaf"]
    course = COURSES.get(meta["course"], "")
    topic = meta["topic"]
    if fam == "course_lesson":
        section = f" \u2014 {meta['section']}" if meta["section"] else ""
        return f"Part of the {course} course on HumachLearn: {leaf}{section}."
    if fam == "section_test":
        return f"Part of the {course} course on HumachLearn: {leaf} section check."
    if fam == "lh_lesson":
        if tier == 0:
            return f"Lesson in {topic} on HumachLearn."
        return f"HumachLearn Learning Hub lesson: {leaf} ({topic})."
    if fam == "lh_topic":
        return f"Learning Hub topic: {leaf} on HumachLearn."
    if fam == "experience":
        return f"Interactive experience: {leaf} on HumachLearn."
    if fam == "model":
        return f"Model reference: {leaf} on HumachLearn."
    if fam == "lab":
        return f"Hands-on lab: {leaf} on HumachLearn."
    if fam == "challenge":
        return f"Practice challenge: {leaf} on HumachLearn."
    if fam == "project":
        return f"Project case study: {leaf} on HumachLearn."
    if fam == "course_index":
        return f"Course overview: {course} on HumachLearn."
    if fam == "learn_path":
        return f"Guided learning path: {leaf} on HumachLearn."
    return f"{meta['final_title'].replace(SUFFIX, '')} on HumachLearn."


def append_context(desc: str, context: str, limit: int = 160) -> str:
    sep = " " if desc and desc[-1] in ".!?" else ". " if desc else ""
    allowed = limit - len(sep) - len(context)
    base = fit_long_description(desc, allowed) if len(desc) > allowed else desc
    if base and base[-1] not in ".!?\u2026":
        base += "."
    return (base + sep + context).strip()


def build_descriptions(metas, titles):
    descs = {}
    for rel, meta in metas.items():
        meta["final_title"] = titles[rel]
        raw = meta["description"]
        if rel in DESCRIPTION_OVERRIDES:
            descs[rel] = DESCRIPTION_OVERRIDES[rel]
            continue
        if rel in PROJECT_DESCRIPTIONS:
            descs[rel] = PROJECT_DESCRIPTIONS[rel]
            continue
        if meta["family"] == "challenge":
            descs[rel] = CHALLENGE_DESCRIPTION.format(leaf=meta["leaf"])
            continue
        if meta["family"] == "not_found":
            descs[rel] = raw or "The requested HumachLearn page could not be found."
            continue
        if raw is None or not raw.strip():
            text = f"{meta['leaf']} on HumachLearn. {GENERIC_TAIL}"
        elif len(raw) > 165:
            text = fit_long_description(raw)
        elif len(raw) < 70:
            text = expand_short_description(rel, raw, meta)
        else:
            text = raw.strip()
        descs[rel] = text

    # Resolve duplicates with factual page-family context.
    for tier in (0, 1):
        groups = defaultdict(list)
        for rel, desc in descs.items():
            if metas[rel]["family"] == "not_found":
                continue
            groups[desc].append(rel)
        dupes = {k: v for k, v in groups.items() if len(v) > 1}
        if not dupes:
            break
        for desc, rels in dupes.items():
            for rel in rels:
                meta = metas[rel]
                ctx = descriptor_context(rel, meta, tier)
                descs[rel] = append_context(desc, ctx)
    return descs


# --------------------------------------------------------------------------- #
# Structured data
# --------------------------------------------------------------------------- #
def org_node():
    return {
        "@type": "EducationalOrganization",
        "@id": f"{SITE}/#organization",
        "name": "HumachLearn",
        "url": f"{SITE}/",
        "logo": {
            "@type": "ImageObject",
            "url": APPLE_ICON,
            "width": 180,
            "height": 180,
        },
        "founder": {"@type": "Person", "name": "Emran Ali"},
        "description": SITE_DESC,
    }


def website_node():
    return {
        "@type": "WebSite",
        "@id": f"{SITE}/#website",
        "url": f"{SITE}/",
        "name": "HumachLearn",
        "description": SITE_DESC,
        "inLanguage": "en",
        "publisher": {"@id": f"{SITE}/#organization"},
    }


def main_entity(rel, meta, canonical, title, desc):
    fam = meta["family"]
    display = title[:-len(SUFFIX)] if title.endswith(SUFFIX) else title
    node = {
        "name": display,
        "description": desc,
        "url": canonical,
        "inLanguage": "en",
        "isPartOf": {"@id": f"{SITE}/#website"},
    }
    if fam == "home":
        return None
    if fam == "course_index":
        node.update({
            "@type": "Course",
            "@id": canonical + "#course",
            "name": COURSES.get(meta["course"], display),
            "provider": {"@id": f"{SITE}/#organization"},
        })
        return node
    if fam in {"course_lesson", "section_test"}:
        course = COURSES.get(meta["course"], "")
        course_url = COURSE_HUB.get(meta["course"], f"{SITE}/courses/")
        node.update({
            "@type": "LearningResource",
            "@id": canonical + "#main",
            "learningResourceType": "Section knowledge check" if fam == "section_test" else "Lesson",
            "isPartOf": [
                {"@id": f"{SITE}/#website"},
                {"@type": "Course", "name": course, "url": course_url},
            ],
            "publisher": {"@id": f"{SITE}/#organization"},
        })
        return node
    if fam == "lh_lesson":
        node.update({
            "@type": "LearningResource",
            "@id": canonical + "#main",
            "learningResourceType": "Lesson",
            "isPartOf": [
                {"@id": f"{SITE}/#website"},
                {"@type": "CollectionPage", "name": "HumachLearn Learning Hub", "url": f"{SITE}/learning-hub/"},
            ],
            "publisher": {"@id": f"{SITE}/#organization"},
        })
        return node
    if fam == "lh_topic":
        node.update({
            "@type": "WebPage",
            "@id": canonical + "#main",
            "isPartOf": {"@type": "CollectionPage", "name": "HumachLearn Learning Hub", "url": f"{SITE}/learning-hub/"},
        })
        return node
    if fam == "experience":
        node.update({
            "@type": "LearningResource",
            "@id": canonical + "#main",
            "learningResourceType": "Interactive experience",
            "isPartOf": [
                {"@id": f"{SITE}/#website"},
                {"@type": "CollectionPage", "name": "HumachLearn Interactive Experiences", "url": f"{SITE}/explore/experiences/"},
            ],
            "publisher": {"@id": f"{SITE}/#organization"},
        })
        return node
    if fam == "model":
        node.update({
            "@type": "LearningResource",
            "@id": canonical + "#main",
            "learningResourceType": "Model reference",
            "publisher": {"@id": f"{SITE}/#organization"},
        })
        return node
    if fam in {"lab", "challenge"}:
        node.update({
            "@type": "LearningResource",
            "@id": canonical + "#main",
            "learningResourceType": "Practice challenge" if fam == "challenge" else "Interactive lab",
            "publisher": {"@id": f"{SITE}/#organization"},
        })
        return node
    if fam == "project":
        node.update({
            "@type": "LearningResource",
            "@id": canonical + "#main",
            "learningResourceType": "Project case study",
            "publisher": {"@id": f"{SITE}/#organization"},
        })
        return node
    if fam == "learn_path":
        node.update({
            "@type": "LearningResource",
            "@id": canonical + "#main",
            "learningResourceType": "Learning path",
            "publisher": {"@id": f"{SITE}/#organization"},
        })
        return node
    node.update({"@type": "WebPage", "@id": canonical + "#main"})
    return node


def breadcrumb_node(rel, crumbs, canonical):
    if not crumbs:
        return None
    page_url = canonical_for(rel)
    items = []
    for pos, (name, href) in enumerate(crumbs, start=1):
        item = normalize_url(urljoin(page_url, href)) if href else canonical
        items.append({
            "@type": "ListItem",
            "position": pos,
            "name": name,
            "item": item,
        })
    return {
        "@type": "BreadcrumbList",
        "@id": canonical + "#breadcrumb",
        "itemListElement": items,
    }


def structured_data(rel, meta, title, desc):
    canonical = canonical_for(rel)
    graph = [website_node(), org_node()]
    main = main_entity(rel, meta, canonical, title, desc)
    if main:
        graph.append(main)
    crumb = breadcrumb_node(rel, meta["crumbs"], canonical)
    if crumb:
        graph.append(crumb)
    return {"@context": "https://schema.org", "@graph": graph}


# --------------------------------------------------------------------------- #
# HTML transformation
# --------------------------------------------------------------------------- #
SEO_BLOCK_RE = re.compile(r"\n*<!-- seo:start -->.*?<!-- seo:end -->\n*", re.S)
META_TAG_RE = re.compile(r'<meta\b[^>]*\bname="description"[^>]*>', re.I)


def strip_managed_head(text: str) -> str:
    if SEO_BLOCK_RE.search(text):
        text = SEO_BLOCK_RE.sub("\n", text)
    text = re.sub(r'<meta\b[^>]*\bname="theme-color"[^>]*>\s*', "", text, flags=re.I)
    text = re.sub(r'<meta\b[^>]*\bcontent="#4f46e5"[^>]*>\s*', "", text, flags=re.I)
    text = re.sub(r'<meta\b[^>]*\bname="robots"[^>]*>\s*', "", text, flags=re.I)
    text = re.sub(r'<link\b[^>]*\brel="canonical"[^>]*>\s*', "", text, flags=re.I)
    text = re.sub(r'<meta\b[^>]*\bproperty="og:[^"]*"[^>]*>\s*', "", text, flags=re.I)
    text = re.sub(r'<meta\b[^>]*\bname="twitter:[^"]*"[^>]*>\s*', "", text, flags=re.I)
    text = re.sub(
        r'<script\b[^>]*\bid="seo-structured-data"[^>]*>.*?</script>\s*',
        "",
        text,
        flags=re.S | re.I,
    )
    text = re.sub(r'<link\b[^>]*\brel="apple-touch-icon"[^>]*>\s*', "", text, flags=re.I)
    return text


def normalize_favicon(text: str) -> str:
    pattern = re.compile(
        r'<link\b(?=[^>]*\brel="icon"[^>]*)(?=[^>]*humachlearn\.svg)[^>]*>', re.I
    )

    def fix(m):
        return re.sub(
            r'<link\b[^>]*\bhref="([^"]*humachlearn\.svg)"[^>]*>',
            lambda h: f'<link href="{h.group(1)}" rel="icon" type="image/svg+xml"/>',
            m.group(0),
            count=1,
        )

    return pattern.sub(fix, text, count=1)


def replace_title(text: str, title: str) -> str:
    escaped = html.escape(title, quote=False)
    new, count = re.subn(
        r"<title[^>]*>.*?</title>",
        lambda m: f"<title>{escaped}</title>",
        text,
        count=1,
        flags=re.S,
    )
    if count == 0:
        new = text.replace("</head>", f"<title>{escaped}</title></head>", 1)
    return new


def replace_description(text: str, desc: str) -> str:
    escaped = html.escape(desc, quote=True)
    tag = f'<meta content="{escaped}" name="description"/>'
    new, count = META_TAG_RE.subn(lambda m: tag, text, count=1)
    if count == 0:
        new = new.replace("</head>", tag + "</head>", 1)
    return new


def build_seo_block(rel, meta, title, desc, prefix, indexable: bool):
    lines = ["<!-- seo:start -->"]
    lines.append(
        f'<link rel="apple-touch-icon" href="{prefix}assets/icons/apple-touch-icon.png" sizes="180x180"/>'
    )
    lines.append('<meta name="theme-color" content="#f4f1ea"/>')
    lines.append('<meta name="theme-color" media="(prefers-color-scheme: dark)" content="#17150f"/>')
    if not indexable:
        lines.append('<meta name="robots" content="noindex, follow"/>')
        lines.append("<!-- seo:end -->")
        return "\n".join(lines)

    canonical = canonical_for(rel)
    lines.append(f'<link rel="canonical" href="{canonical}"/>')
    lines.append('<meta name="robots" content="index, follow, max-image-preview:large"/>')
    og_type = "website" if meta["family"] in {
        "home", "course_index", "courses_hub", "lh_hub", "experiences_hub",
        "challenges_hub", "projects_hub", "models_hub", "about", "reference", "resource", "hub",
    } else "article"
    esc_title = html.escape(title, quote=True)
    esc_desc = html.escape(desc, quote=True)
    lines += [
        f'<meta property="og:type" content="{og_type}"/>',
        '<meta property="og:site_name" content="HumachLearn"/>',
        '<meta property="og:locale" content="en_US"/>',
        f'<meta property="og:title" content="{esc_title}"/>',
        f'<meta property="og:description" content="{esc_desc}"/>',
        f'<meta property="og:url" content="{canonical}"/>',
        f'<meta property="og:image" content="{OG_IMAGE}"/>',
        '<meta property="og:image:width" content="1200"/>',
        '<meta property="og:image:height" content="630"/>',
        '<meta property="og:image:alt" content="HumachLearn Linked H mark on paper with the tagline \u201cUnderstand how data thinks.\u201d"/>',
        '<meta name="twitter:card" content="summary_large_image"/>',
        f'<meta name="twitter:title" content="{esc_title}"/>',
        f'<meta name="twitter:description" content="{esc_desc}"/>',
        f'<meta name="twitter:image" content="{OG_IMAGE}"/>',
        '<meta name="twitter:image:alt" content="HumachLearn Linked H mark on paper with the tagline \u201cUnderstand how data thinks.\u201d"/>',
    ]
    data = structured_data(rel, meta, title, desc)
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    lines.append(
        f'<script id="seo-structured-data" type="application/ld+json">{payload}</script>'
    )
    lines.append("<!-- seo:end -->")
    return "\n".join(lines)


def image_dimensions(path: Path):
    suffix = path.suffix.lower()
    if suffix == ".svg":
        head = path.read_text(encoding="utf-8", errors="ignore")[:2000]
        m = re.search(r"<svg[^>]*>", head)
        if not m:
            return None
        tag = m.group(0)
        w = re.search(r'\bwidth="([0-9.]+)', tag)
        h = re.search(r'\bheight="([0-9.]+)', tag)
        vb = re.search(r'\bviewBox="\s*[-0-9.]+\s+[-0-9.]+\s+([0-9.]+)\s+([0-9.]+)', tag)
        if w and h:
            return round(float(w.group(1))), round(float(h.group(1)))
        if vb:
            return round(float(vb.group(1))), round(float(vb.group(2)))
        return None
    try:
        from PIL import Image  # optional dependency, only for raster assets
        with Image.open(path) as im:
            return im.size
    except Exception:
        return None


def add_image_dimensions(text: str, rel: str, cache: dict) -> str:
    page_dir = (ROOT / rel).parent

    def fix(match):
        tag = match.group(0)
        if not re.search(r'\bsrc="', tag):
            return tag
        if re.search(r"\bwidth=", tag) and re.search(r"\bheight=", tag):
            return tag
        src = re.search(r'\bsrc="([^"]*)"', tag).group(1)
        if re.match(r"^(https?:)?//", src) or src.startswith("data:"):
            return tag
        path = (page_dir / src.split("?")[0].split("#")[0]).resolve()
        key = str(path)
        if key not in cache:
            cache[key] = image_dimensions(path) if path.exists() else None
        dims = cache[key]
        if not dims:
            return tag
        w, h = dims
        out = tag
        if not re.search(r"\bwidth=", out):
            out = out[:-2] + f' width="{w}"/>' if out.endswith("/>") else out[:-1] + f' width="{w}">'
        if not re.search(r"\bheight=", out):
            out = out[:-2] + f' height="{h}"/>' if out.endswith("/>") else out[:-1] + f' height="{h}">'
        return out

    return re.sub(r"<img\b[^>]*>", fix, text)


ALT_TEMPLATES = {
    "index.html": "{title} illustration",
    "courses/index.html": "{title} course illustration",
    "learn/index.html": "{title} learning path illustration",
    "explore/index.html": "{title} interactive experience illustration",
    "explore/experiences/index.html": "{title} interactive experience illustration",
    "projects/index.html": "{title} case study illustration",
}


def fill_empty_alts(text: str, rel: str) -> str:
    """Give decorative card images a contextual alt drawn from their card heading."""
    template = ALT_TEMPLATES.get(rel)
    if not template:
        return text
    out = []
    pos = 0
    for match in re.finditer(r'<img\b[^>]*\balt=""[^>]*>', text):
        rest = text[match.end() : match.end() + 1400]
        next_img = rest.find("<img")
        if next_img != -1:
            rest = rest[:next_img]
        heading = re.search(r"<h[1-4][^>]*>(.*?)</h[1-4]>", rest, re.S)
        if not heading:
            continue
        title = clean_text(heading.group(1))
        if not title:
            continue
        alt = html.escape(template.format(title=title), quote=True)
        out.append(text[pos : match.start()])
        out.append(match.group(0).replace('alt=""', f'alt="{alt}"', 1))
        pos = match.end()
    if not out:
        return text
    out.append(text[pos:])
    return "".join(out)


def process_regular(rel: str, text: str, titles: dict, descs: dict, metas: dict, dim_cache: dict) -> str:
    meta = metas[rel]
    title = titles[rel]
    desc = descs.get(rel, meta["description"] or "")
    indexable = meta["family"] != "not_found"
    prefix = "../" * (len(Path(rel).parts) - 1)

    was_listed = False
    out = strip_managed_head(text)
    out = replace_title(out, title)
    out = replace_description(out, desc)
    out = fill_empty_alts(out, rel)
    out = normalize_favicon(out)
    if 'rel="icon"' not in out:
        icon = f'<link href="{prefix}assets/icons/humachlearn.svg" rel="icon" type="image/svg+xml"/>'
        out = out.replace("</head>", icon + "</head>", 1)
    out = add_image_dimensions(out, rel, dim_cache)
    meta["_current_head"] = out
    block = build_seo_block(rel, meta, title, desc, prefix, indexable)
    if "</head>" not in out:
        raise ValueError(f"missing </head> in {rel}")
    out = out.replace("</head>", block + "\n</head>", 1)
    return out


def process_stub(rel: str, text: str) -> str:
    page_url = canonical_for(rel)
    if "<html>" in text:
        text = text.replace("<html>", '<html lang="en">', 1)

    def fix_canonical(match):
        tag = match.group(0)
        hm = re.search(r'href="([^"]*)"', tag)
        if not hm:
            return tag
        target = normalize_url(urljoin(page_url, html.unescape(hm.group(1))))
        return re.sub(r'href="[^"]*"', f'href="{target}"', tag, count=1)

    text = re.sub(
        r'<link\b(?=[^>]*\brel="canonical")[^>]*>', fix_canonical, text, count=1, flags=re.I
    )
    text = re.sub(r'<meta\b[^>]*\bname="robots"[^>]*>\s*', "", text, flags=re.I)
    robots = '<meta name="robots" content="noindex, follow"/>'
    text = text.replace("</head>", robots + "</head>", 1)
    return text


def write_sitemap(regular_rels):
    urls = sorted({canonical_for(rel) for rel in regular_rels if rel != "404.html"})
    urls = [f"{SITE}/"] + [u for u in urls if u != f"{SITE}/"]
    body = "\n".join(f"  <url><loc>{html.escape(u)}</loc></url>" for u in urls)
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{body}\n"
        "</urlset>\n"
    )
    (ROOT / "sitemap.xml").write_text(xml, encoding="utf-8")
    return len(urls)


def write_robots():
    robots = (
        "User-agent: *\n"
        "Allow: /\n"
        "\n"
        f"Sitemap: {SITE}/sitemap.xml\n"
    )
    (ROOT / "robots.txt").write_text(robots, encoding="utf-8")


def collect_pages():
    regular, stubs = {}, {}
    for path in sorted(ROOT.rglob("*.html")):
        if any(part in SKIP_PARTS for part in path.parts):
            continue
        rel = path.relative_to(ROOT).as_posix()
        text = path.read_text(encoding="utf-8")
        if 'http-equiv="refresh"' in text:
            stubs[rel] = text
        else:
            regular[rel] = text
    return regular, stubs


def main():
    regular, stubs = collect_pages()
    metas = {}
    for rel, text in regular.items():
        fam = family_of(rel)
        crumbs = parse_breadcrumb(text)
        title = parse_title(text)
        base = title[:-len(SUFFIX)] if title.endswith(SUFFIX) else title
        eyebrow = parse_eyebrow(text)
        section = eyebrow.split(" \u00b7 ")[0].strip() if eyebrow else ""
        meta = {
            "family": fam,
            "crumbs": crumbs,
            "title": title,
            "description": parse_description(text),
            "eyebrow": eyebrow,
            "section": section,
            "h1": parse_h1(text),
            "course": course_of(rel),
            "topic": topic_of(rel, crumbs),
        }
        if fam == "learn_path":
            meta["leaf"] = f"{meta['h1']} learning path" if meta["h1"] else base
        elif fam == "lab":
            meta["leaf"] = LEAF_OVERRIDES.get(base, base)
        elif rel in TITLE_OVERRIDES:
            meta["leaf"] = base
        else:
            meta["leaf"] = base_leaf(rel, fam, title, crumbs, meta["h1"])
        metas[rel] = meta

    titles = build_titles(metas)
    descs = build_descriptions(metas, titles)

    dim_cache = {}
    changed = 0
    for rel, text in regular.items():
        out = process_regular(rel, text, titles, descs, metas, dim_cache)
        if out != text:
            (ROOT / rel).write_text(out, encoding="utf-8")
            changed += 1
    for rel, text in stubs.items():
        out = process_stub(rel, text)
        if out != text:
            (ROOT / rel).write_text(out, encoding="utf-8")
            changed += 1

    write_robots()
    count = write_sitemap(list(regular))
    print(f"Updated {changed} pages; sitemap lists {count} URLs; {len(stubs)} redirect stubs excluded.")


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
