"""Idempotent visual refinements applied after the academy migration.

- Points every experience, project and learning-path card at its own local photo.
- Adds the project photo to each case-study hero.
- Keeps the single Linked H mark in every header/footer/favicon lockup.
- Removes the hero reveal stamp and turns the old reveal meter into the learner's stored progress bar.
- Renames the hero subject chips to "Data Analytics" and "Data Science".
"""
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parents[1]
MAP = json.loads((ROOT / "scripts/academy-images.json").read_text(encoding="utf-8"))
EXP = MAP["experience_images"]
PROJ = MAP["project_images"]
SCHOOL = {
    "python": MAP["school_images"]["python"],
    "data-analytics": MAP["school_images"]["analytics"],
    "data-science": MAP["school_images"]["science"],
    "machine-learning": MAP["school_images"]["machine-learning"],
}
MARK_SVG = (
    '<svg viewBox="0 0 64 64" aria-hidden="true">'
    '<rect x="1.5" y="1.5" width="61" height="61" rx="14" fill="#f4f1ea" stroke="#17150f" stroke-width="3"/>'
    '<rect x="11.5" y="12.5" width="15" height="39" rx="7.5" fill="none" stroke="#17150f" stroke-width="5.6"/>'
    '<rect x="37.5" y="12.5" width="15" height="39" rx="7.5" fill="none" stroke="#1e3a32" stroke-width="5.6"/>'
    '<rect x="19.5" y="28.2" width="25" height="7.6" rx="3.8" fill="#f0532b" stroke="#f4f1ea" stroke-width="2.4"/>'
    '</svg>'
)
MARK_HTML = f'<span class="academy-mark" aria-hidden="true">{MARK_SVG}</span>'
OLD_PROGRESS = (
    '<div class="academy-reveal-row"><span>Photograph revealed</span><output>0%</output></div>\n'
    '    <div class="academy-reveal-meter" aria-hidden="true"><span></span></div>'
)
NEW_PROGRESS = (
    '<div class="academy-reveal-row"><span>Your progress</span><output data-hero-progress>0%</output></div>\n'
    '    <div class="academy-reveal-meter" role="progressbar" aria-label="Your progress in this learning path" '
    'aria-valuemin="0" aria-valuemax="100" aria-valuenow="0"><span></span></div>\n'
    '    <small class="academy-progress-note" data-hero-progress-note>0 of 171 lessons complete</small>'
)


def card_anchor(match, prefix):
    anchor = match.group(0)
    href = re.search(r'href="([^"]+)"', anchor)
    if not href or '<img' not in anchor:
        return anchor
    stem = Path(href.group(1)).stem
    filename = EXP.get(stem) or PROJ.get(stem)
    if not filename and 'class="academy-school"' in anchor:
        filename = SCHOOL.get(stem)
    if not filename:
        return anchor
    src = f"{prefix}assets/images/academy/{filename}.webp"
    return re.sub(r'(\bclass="[^"]*(?:academy-card-image|brand-logo-svg|academy-hero-photo)[^"]*"[^>]*\bsrc=")[^"]*"',
                  lambda m: m.group(1) + src + '"', anchor, count=1) if 'academy-card-image' in anchor else \
        re.sub(r'(<img\b[^>]*\bsrc=")[^"]*"', lambda m: m.group(1) + src + '"', anchor, count=1)


def refine(text, rel):
    prefix = "../" * (len(Path(rel).parts) - 1)

    # Header/footer: one Linked H mark everywhere (replaces any earlier SVG).
    text = re.sub(
        r'(<span[^>]*class="academy-mark"[^>]*>)\s*<svg[^>]*>.*?</svg>\s*(</span>)',
        lambda m: m.group(1) + MARK_SVG + m.group(2),
        text,
        flags=re.S,
    )

    # Footer: graduation mark in place of the old open-book image, and no giant wordmark.
    def footer_fix(match):
        footer = match.group(0)
        footer = re.sub(r'<span[^>]*class="brand-mark"[^>]*>\s*<img[^>]*>\s*</span>', MARK_HTML, footer, flags=re.S)
        footer = re.sub(r'<div[^>]*class="[^"]*academy-footer-word[^"]*"[^>]*>.*?</div>\s*', '', footer, flags=re.S)
        return footer
    text = re.sub(r'<footer\b[\s\S]*?</footer>', footer_fix, text)

    # Home hero: no circular stamp; meter becomes the stored learner-progress bar.
    text = re.sub(r'\s*<div class="academy-reveal-stamp"[^>]*>[\s\S]*?</div>', '', text)
    text = text.replace(OLD_PROGRESS, NEW_PROGRESS)

    # Home hero: subject chips use the full path names.
    def subject_labels(match):
        block = match.group(0)
        block = block.replace('aria-pressed="false">Analytics</button>', 'aria-pressed="false">Data Analytics</button>')
        block = block.replace('aria-pressed="false">Science</button>', 'aria-pressed="false">Data Science</button>')
        return block
    text = re.sub(r'<div class="academy-subjects"[^>]*>[\s\S]*?</div>', subject_labels, text)

    # Card photos.
    text = re.sub(r'<a\b[^>]*>[\s\S]*?</a>', lambda m: card_anchor(m, prefix), text)

    # Project case-study hero image.
    slug = Path(rel).stem
    if rel.startswith("projects/") and slug in PROJ and "project-detail-image" not in text:
        filename = PROJ[slug]
        hero = re.search(r'(<section[^>]*class="[^"]*project-hero[^"]*"[^>]*>)([\s\S]*?)(</section>)', text)
        if hero:
            title = re.search(r'<h1>(.*?)</h1>', hero.group(2), re.S)
            alt = re.sub(r'<[^>]+>', '', title.group(1)).strip() if title else "Humach case study"
            alt = (alt.replace('"', '&quot;'))
            img = (f'<img class="academy-detail-image project-detail-image" '
                   f'src="{prefix}assets/images/academy/{filename}.webp" alt="{alt} — project preview" '
                   f'width="1200" height="800" loading="lazy"/>')
            text = text[:hero.start()] + hero.group(1) + hero.group(2) + img + hero.group(3) + text[hero.end():]
    return text


def main():
    changed = 0
    for path in sorted(ROOT.rglob("*.html")):
        if any(x in path.parts for x in ("node_modules", "docs", ".superpowers", ".git")):
            continue
        rel = path.relative_to(ROOT).as_posix()
        text = path.read_text(encoding="utf-8")
        if 'data-academy-version="1"' not in text:
            continue
        updated = refine(text, rel)
        if updated != text:
            path.write_text(updated, encoding="utf-8")
            changed += 1
    print(f"Refined {changed} pages.")


if __name__ == "__main__":
    main()
