"""Inject the shared Linked H preloader boot into every regular HumachLearn page.

The boot script is placed immediately after <meta charset> so it runs before any
external (CDN) scripts or stylesheets can block the parser. The overlay markup
lives in an inert <template> in the head and is mounted by preloader.js only
when a slow load actually crosses the delay threshold.

Idempotent: marked head blocks are replaced in place; legacy body blocks are
removed. Redirect stubs and docs tooling are left untouched.
"""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
SKIP_PARTS = {"node_modules", "docs", ".superpowers", ".git", ".idea"}

HEAD_RE = re.compile(
    r"\s*<!-- hl-preloader:head:start -->.*?<!-- hl-preloader:head:end -->\n?",
    re.S,
)
BODY_RE = re.compile(
    r"\s*<!-- hl-preloader:body:start -->.*?<!-- hl-preloader:body:end -->\n?",
    re.S,
)
CHARSET_RE = re.compile(
    r'<meta\b[^>]*\bcharset\s*=\s*["\']?utf-8["\']?[^>]*>',
    re.I,
)

MARKUP = (
    '<div class="hl-preloader" data-hl-preloader aria-hidden="true" role="status" '
    'aria-live="polite" aria-label="Loading HumachLearn">'
    '<div class="hl-preloader__panel">'
    '<svg class="hl-preloader__mark" viewBox="0 0 64 64" aria-hidden="true" focusable="false">'
    '<rect class="hl-preloader__frame" x="1.5" y="1.5" width="61" height="61" rx="14" '
    'fill="#f4f1ea" stroke="#17150f" stroke-width="3"/>'
    '<rect class="hl-preloader__loop hl-preloader__loop--human" pathLength="100" '
    'x="11.5" y="12.5" width="15" height="39" rx="7.5" fill="none" stroke="#17150f" stroke-width="5.6"/>'
    '<rect class="hl-preloader__loop hl-preloader__loop--machine" pathLength="100" '
    'x="37.5" y="12.5" width="15" height="39" rx="7.5" fill="none" stroke="#1e3a32" stroke-width="5.6"/>'
    '<rect class="hl-preloader__link" x="19.5" y="28.2" width="25" height="7.6" rx="3.8" '
    'fill="#f0532b" stroke="#f4f1ea" stroke-width="2.4"/>'
    '</svg>'
    '<p class="hl-preloader__word">HumachLearn</p>'
    '<p class="hl-preloader__tagline">Understand how data thinks.</p>'
    '<div class="hl-preloader__track" aria-hidden="true"><span class="hl-preloader__bar"></span></div>'
    '</div>'
    '</div>'
)


def head_block(prefix):
    return (
        "<!-- hl-preloader:head:start -->"
        f'<script src="{prefix}assets/js/preloader.js"></script>'
        f'<link rel="stylesheet" href="{prefix}assets/css/preloader.css"/>'
        '<template id="hl-preloader-template">'
        f"{MARKUP}"
        "</template>"
        "<!-- hl-preloader:head:end -->"
    )


def inject(text, rel):
    prefix = "../" * (len(Path(rel).parts) - 1)
    text = HEAD_RE.sub("", text)
    text = BODY_RE.sub("", text)
    if "</head>" not in text:
        raise ValueError(f"missing </head> in {rel}")
    charset = CHARSET_RE.search(text)
    if charset:
        index = charset.end()
    else:
        head = re.search(r"<head\b[^>]*>", text, re.I)
        if not head:
            raise ValueError(f"missing <head> in {rel}")
        index = head.end()
    return text[:index] + head_block(prefix) + text[index:]


def main():
    changed = 0
    pages = 0
    for path in sorted(ROOT.rglob("*.html")):
        if any(part in SKIP_PARTS for part in path.relative_to(ROOT).parts):
            continue
        text = path.read_text(encoding="utf-8")
        if 'data-academy-version="1"' not in text:
            continue
        pages += 1
        updated = inject(text, path.relative_to(ROOT).as_posix())
        if updated != text:
            path.write_text(updated, encoding="utf-8")
            changed += 1
    print(f"Preloader present on {pages} pages; {changed} changed.")


if __name__ == "__main__":
    main()
