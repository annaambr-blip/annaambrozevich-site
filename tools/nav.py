"""Rewrite the header navigation on the English pages.

Usage: python3 tools/nav.py
Each page gets the same menu: About | Human OS (Multipotentials, Self-Learning Stack,
Irreplaceability Index, Toolkit) | Research | Impact | Work with me. Desktop and mobile menus
are rewritten in place; everything else on the page is left untouched.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# page path -> (current key, desktop nav class, mobile nav class)
PAGES = {
    "index.html": ("home", "main", "menu"),
    "stack/index.html": ("stack", "main", "menu"),
    "stack/staying-irreplaceable/index.html": ("stack", "main", "menu"),
    "multipotentials/index.html": ("mp", "main", "menu"),
    "human-os/index.html": ("hos", "main", "menu"),
    "impact/index.html": ("impact", "main", "menu"),
    "irreplaceability-index/index.html": ("index", "smain", "smenu"),
    "irreplaceability-index/test/index.html": ("index", "smain", "smenu"),
    "toolkit/digital-office-audit/index.html": ("toolkit", "main", "menu"),
    "research/index.html": ("research", "main", "menu"),
}

SUB = [
    ("mp", "/multipotentials/", "Multipotentials", "Identity and life design"),
    ("stack", "/stack/", "The Self-Learning Stack", "Learning and human development"),
    ("index", "/irreplaceability-index/", "Irreplaceability Index", "Test and live results"),
    ("toolkit", "/toolkit/digital-office-audit/", "Toolkit", "Practical checklists, free"),
]


def items(home):
    about = "#about" if home else "/#about"
    contact = "#contact" if home else "/#contact"
    return about, contact


def cur(key, k):
    return ' class="cur" aria-current="page"' if key == k else ""


def desktop(key, cls):
    about, contact = items(key == "home")
    hos_cur = key in ("hos", "mp", "stack", "index", "toolkit")
    sub = "".join(
        f'<a href="{href}"{cur(key, k)}>{name}<small>{note}</small></a>' for k, href, name, note in SUB
    )
    return (
        f'<nav class="{cls} navx" aria-label="Main">'
        f'<a href="{about}">About</a>'
        f'<div class="dd"><a href="/human-os/"{" class=\"cur\"" if hos_cur else ""}'
        f'{" aria-current=\"page\"" if key == "hos" else ""}>Human OS</a>'
        f'<div class="ddm"><div>{sub}</div></div></div>'
        f'<a href="/research/"{cur(key, "research")}>Research</a>'
        f'<a href="/impact/"{cur(key, "impact")}>Impact</a>'
        f'<a href="{contact}">Work with me</a>'
        f"</nav>"
    )


def mobile_links(key):
    about, contact = items(key == "home")
    sub = "".join(f'<a href="{href}"{cur(key, k)}>{name}</a>' for k, href, name, _ in SUB)
    return (
        f'<a href="{about}">About</a>'
        f'<a href="/human-os/"{cur(key, "hos")}>Human OS</a>'
        f'<div class="msub">{sub}</div>'
        f'<a href="/research/"{cur(key, "research")}>Research</a>'
        f'<a href="/impact/"{cur(key, "impact")}>Impact</a>'
        f'<a href="{contact}">Work with me</a>'
    )


def apply(path, key, dcls, mcls):
    p = ROOT / path
    if not p.exists():
        return f"skip {path} (missing)"
    t = p.read_text()
    t, n1 = re.subn(rf'<nav class="{dcls}(?: navx)?" aria-label="Main">.*?</nav>', desktop(key, dcls), t, count=1, flags=re.S)
    # mobile: replace the links that come before the social block
    pat = rf'(<nav class="{mcls}" id="{mcls}" aria-label="Mobile">)(.*?)(<div class="m?s?social|<div class="msoc|</nav>)'
    t, n2 = re.subn(pat, lambda m: m.group(1) + "\n    " + mobile_links(key) + "\n    " + m.group(3), t, count=1, flags=re.S)
    if '/assets/nav.css' not in t:
        t = t.replace("</head>", '<link rel="stylesheet" href="/assets/nav.css">\n</head>', 1)
    p.write_text(t)
    return f"{path}: desktop {n1}, mobile {n2}"


if __name__ == "__main__":
    for path, (key, d, m) in PAGES.items():
        print(apply(path, key, d, m))
