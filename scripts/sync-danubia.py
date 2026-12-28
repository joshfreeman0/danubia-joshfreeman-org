#!/usr/bin/env python3
"""Copy Danubia from joshfreeman0.github.io and reapply danubia.joshfreeman.org link fixes."""

from __future__ import annotations

import argparse
import os
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE_HOST = "danubia.joshfreeman.org"
SITE_ORIGIN = f"https://{SITE_HOST}"
MAIN_ORIGIN = "https://joshfreeman.org"

KEEP_NAMES = {
    ".git",
    ".github",
    ".gitignore",
    ".nojekyll",
    "CNAME",
    "README.md",
    "scripts",
    "search.js",
}

MAIN_SITE_PATHS = (
    ("/vr/", f"{MAIN_ORIGIN}/vr/"),
    ("/map/", f"{MAIN_ORIGIN}/map/"),
    ("/magdeburg/", f"{MAIN_ORIGIN}/magdeburg/"),
    ("/nordia/", f"{MAIN_ORIGIN}/nordia/"),
)

# Same Danubia trim as joshfreeman0.github.io PR 49. Applied after copy so a
# later sync cannot restore Diamond / United States / Five-Pillar framing.
GOVERNMENT_TRIMS = (
    (
        "DANUBIA — Eastern Administrative City of the Diamond",
        "DANUBIA — European Administrative City on the Danube",
    ),
    (
        "the Diamond’s eastern administrative city for Europe, on a 16×16 km Danube plan",
        "a European administrative city on a 16×16 km Danube plan",
    ),
    (
        "Danubia as the Diamond’s eastern administrative city for Europe, at 48.0067° N, 17.1605° E.",
        "Danubia as a European administrative city at 48.0067° N, 17.1605° E.",
    ),
    (
        "Danubia administers Europe from the Danube tri-border as the eastern city of the Diamond.",
        "Danubia administers Europe from the Danube tri-border.",
    ),
    (
        '    <a class="top-btn" href="/us/">The Diamond</a>\n',
        "",
    ),
    (
        '    <a class="top-btn" href="https://diamond.joshfreeman.org/">The Diamond</a>\n',
        "",
    ),
    (
        "The Diamond’s eastern administrative city, responsible for administering Europe from the Austria–Slovakia–Hungary Danube tri-border.",
        "A European administrative city at the Austria–Slovakia–Hungary Danube tri-border.",
    ),
    (
        'The <b>Diamond</b> is the ten-mile federal district whose south corner is at Jones Point. Danubia is proposed as its eastern administrative city: a shared administration for Europe, not a conquest or annexation. The city plan on this page remains the 16 × 16 km Danube diamond. <a href="/us/">Read the Diamond at Jones Point →</a>',
        "Danubia is proposed as a shared administration for Europe, not a conquest or annexation. The city plan on this page is the 16 × 16 km Danube diamond.",
    ),
    (
        'The <b>Diamond</b> is the ten-mile federal district whose south corner is at Jones Point. Danubia is proposed as its eastern administrative city: a shared administration for Europe, not a conquest or annexation. The city plan on this page remains the 16 × 16 km Danube diamond. <a href="https://diamond.joshfreeman.org/">Read the Diamond at Jones Point →</a>',
        "Danubia is proposed as a shared administration for Europe, not a conquest or annexation. The city plan on this page is the 16 × 16 km Danube diamond.",
    ),
    (
        'title="Open the Governance slide: Danubia as the Diamond’s eastern administrative city">Eastern city of the Diamond</a>',
        'title="Open the Governance slide: Danubia as a European administrative city">European administrative city</a>',
    ),
    (
        '      <a class="btn-outline" href="/us/">The Diamond →</a>\n',
        "",
    ),
    (
        '      <a class="btn-outline" href="https://diamond.joshfreeman.org/">The Diamond →</a>\n',
        "",
    ),
    (
        "applies that civic logic on the Danube as the Diamond’s eastern administrative city — a shared seat",
        "applies that civic logic on the Danube as a shared seat",
    ),
    (
        "Danubia: Eastern Administrative City &amp; Neutral District (NUTS 1: DN0)",
        "Danubia: European Administrative City &amp; Neutral District (NUTS 1: DN0)",
    ),
    (
        "is the Diamond’s eastern administrative city and the civic seat for administering Europe.",
        "is the civic seat for administering Europe.",
    ),
    (
        ' The Diamond itself is described on the <a href="/us/">United States page</a>.',
        "",
    ),
    (
        ' The Diamond itself is described on the <a href="https://diamond.joshfreeman.org/">United States page</a>.',
        "",
    ),
    (
        "administration of Europe from the Diamond’s eastern city.",
        "administration of Europe from the Danube tri-border.",
    ),
    (
        "run from Danubia as the Diamond’s eastern administrative city.",
        "run from Danubia.",
    ),
    (
        ' The Diamond has its own counterpart system, described on the <a href="/us/">United States page</a>.',
        "",
    ),
    (
        ' The Diamond has its own counterpart system, described on the <a href="https://diamond.joshfreeman.org/">United States page</a>.',
        "",
    ),
    (
        "run from Danubia, the Diamond’s eastern administrative city.",
        "run from Danubia.",
    ),
    (
        "run from Danubia, the Diamond’s eastern city,",
        "run from Danubia,",
    ),
    (
        """      <a class="res-link" href="/us/">
        <div><div class="r-title">The Diamond — United States page</div><div class="r-sub">The ten-mile federal district, with its south corner at Jones Point. Danubia is proposed as its eastern administrative city.</div></div>
        <span class="arrow">→</span>
      </a>
""",
        "",
    ),
    (
        """      <a class="res-link" href="https://diamond.joshfreeman.org/">
        <div><div class="r-title">The Diamond — United States page</div><div class="r-sub">The ten-mile federal district, with its south corner at Jones Point. Danubia is proposed as its eastern administrative city.</div></div>
        <span class="arrow">→</span>
      </a>
""",
        "",
    ),
    (
        """      <a class="res-link" href="/governance/">
        <div><div class="r-title">Five-Pillar Imperial Governance &amp; 1692 Charter</div><div class="r-sub">Danubia as Eastern Governance, beside Rome, Ama, Thebes, and Eastwood, with the 1692 North American Commonwealth Charter</div></div>
        <span class="arrow">→</span>
      </a>
""",
        "",
    ),
    (
        """      <a class="res-link" href="https://joshfreeman.org/governance/">
        <div><div class="r-title">Five-Pillar Imperial Governance &amp; 1692 Charter</div><div class="r-sub">Danubia as Eastern Governance, beside Rome, Ama, Thebes, and Eastwood, with the 1692 North American Commonwealth Charter</div></div>
        <span class="arrow">→</span>
      </a>
""",
        "",
    ),
    (
        ' · <a href="/governance/">Five-Pillar Governance</a>',
        "",
    ),
    (
        ' · <a href="https://joshfreeman.org/governance/">Five-Pillar Governance</a>',
        "",
    ),
)

REMOVED_URL_MARKERS = (
    "diamond.joshfreeman.org",
    "joshfreeman.org/us",
    "joshfreeman.org/governance",
    'href="/us',
    "href='/us",
    'href="/governance',
    "href='/governance",
)


def die(message: str) -> None:
    print(f"sync-danubia: {message}", file=sys.stderr)
    raise SystemExit(1)


def copy_tree(src: Path, dest: Path) -> None:
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(src, dest)


def clear_generated(root: Path) -> None:
    for child in root.iterdir():
        if child.name in KEEP_NAMES:
            continue
        if child.is_dir():
            shutil.rmtree(child)
        else:
            child.unlink()


def trim_government_framing(text: str) -> str:
    for old, new in GOVERNMENT_TRIMS:
        text = text.replace(old, new)
    return text


def rewrite_root_relative(text: str) -> str:
    for old, new in MAIN_SITE_PATHS:
        text = text.replace(f'href="{old}', f'href="{new}')
        text = text.replace(f"href='{old}", f"href='{new}")
        text = text.replace(f'href="{old[:-1]}?', f'href="{new[:-1]}?')
    # Rewrite Home before /danubia/, otherwise the new Danubia home links
    # would be rewritten to joshfreeman.org.
    text = text.replace('href="/"', f'href="{MAIN_ORIGIN}/"')
    text = text.replace("href='/'", f"href='{MAIN_ORIGIN}/'")
    text = text.replace('href="/danubia/"', 'href="/"')
    text = text.replace('href="/danubia"', 'href="/"')
    return text


def rewrite_html(text: str) -> str:
    text = trim_government_framing(text)
    text = text.replace(f"{MAIN_ORIGIN}/danubia/", f"{SITE_ORIGIN}/")
    text = text.replace(f"{MAIN_ORIGIN}/danubia", SITE_ORIGIN)
    text = rewrite_root_relative(text)
    text = text.replace("url.host = 'joshfreeman.org';", f"url.host = '{SITE_HOST}';")
    text = text.replace('url.host = "joshfreeman.org";', f'url.host = "{SITE_HOST}";')
    text = text.replace("url.pathname = '/danubia/';", "url.pathname = '/';")
    text = text.replace('url.pathname = "/danubia/";', 'url.pathname = "/";')
    return text


def strip_united_states_search(text: str) -> str:
    text = text.replace("          arr = withUnitedStates(arr);\n", "")
    text = re.sub(
        r"\n  var US_PAGE = \{.*?\n  function collapseAbbrev\(s\) \{",
        "\n  function collapseAbbrev(s) {",
        text,
        count=1,
        flags=re.S,
    )
    text = re.sub(
        r"\n      if \(US_QUERY\[q\] && \(e\.url === '/us/' \|\| e\.url === '/us'(?: \|\| e\.url === 'https://diamond\.joshfreeman\.org/' \|\| e\.url === 'https://joshfreeman\.org/us/')?\)\) score \+= 400;",
        "",
        text,
        count=1,
    )
    return text


def rewrite_search_js(text: str) -> str:
    replacements = [
        (
            "var INDEX_URL = '/search-index.json';",
            "var INDEX_URL = 'https://joshfreeman.org/search-index.json';",
        ),
        (
            "indexPromise = fetch(INDEX_URL, { credentials: 'same-origin' })",
            "indexPromise = fetch(INDEX_URL, { credentials: 'omit', mode: 'cors' })",
        ),
        (
            "      if (/^\\/(danubia|albion|nordia)\\//.test(location.pathname) && !/^\\/danubia\\/parliament/.test(location.pathname)) document.body.classList.add('jfs-fab-bottom');",
            "      if ((location.pathname === '/' || location.pathname === '/index.html') && !/^\\/parliament/.test(location.pathname)) document.body.classList.add('jfs-fab-bottom');",
        ),
    ]
    for old, new in replacements:
        if old not in text:
            die(f"search.js patch point missing: {old}")
        text = text.replace(old, new, 1)

    text = strip_united_states_search(text)

    helper = """
  function isRemovedDestination(url) {
    url = String(url || '');
    return (
      url.indexOf('diamond.joshfreeman.org') >= 0 ||
      url === '/us' || url === '/us/' || url.indexOf('/us/') === 0 || url.indexOf('/us#') === 0 ||
      url === '/governance' || url === '/governance/' || url.indexOf('/governance/') === 0 || url.indexOf('/governance#') === 0 ||
      url === 'https://joshfreeman.org/us' || url.indexOf('https://joshfreeman.org/us/') === 0 || url.indexOf('https://joshfreeman.org/us#') === 0 ||
      url === 'https://joshfreeman.org/governance' || url.indexOf('https://joshfreeman.org/governance/') === 0 || url.indexOf('https://joshfreeman.org/governance#') === 0
    );
  }

  function rewriteResultUrl(url) {
    url = String(url || '');
    if (isRemovedDestination(url)) return '';
    if (/^https?:\\/\\//i.test(url)) {
      if (url.indexOf('https://joshfreeman.org/danubia/') === 0) return url.replace('https://joshfreeman.org/danubia', '');
      if (url === 'https://joshfreeman.org/danubia') return '/';
      return url;
    }
    if (url === '/danubia' || url === '/danubia/') return '/';
    if (url.indexOf('/danubia/') === 0) return url.slice('/danubia'.length);
    if (url.charAt(0) === '/') return 'https://joshfreeman.org' + url;
    return url;
  }
"""
    needle = "  function loadIndex() {"
    if needle not in text:
        die("search.js loadIndex() not found")
    text = text.replace(needle, helper + "\n  function loadIndex() {", 1)

    old_map = "            return { title: e.title, url: e.url, category: e.category || 'Page', excerpt: e.excerpt || '', _t: t, _k: k, _x: x, _tw: words(t), _kw: words(k), _depth: e.url.indexOf('#') >= 0 ? 1 : 0, _art: /^art gallery painting/.test(k) ? 1 : 0 };"
    new_map = "            var rewritten = rewriteResultUrl(e.url);\n            if (!rewritten) return null;\n            return { title: e.title, url: rewritten, category: e.category || 'Page', excerpt: e.excerpt || '', _t: t, _k: k, _x: x, _tw: words(t), _kw: words(k), _depth: rewritten.indexOf('#') >= 0 ? 1 : 0, _art: /^art gallery painting/.test(k) ? 1 : 0 };"
    if old_map not in text:
        die("search.js index map line not found")
    text = text.replace(old_map, new_map, 1)

    old_map_end = "_art: /^art gallery painting/.test(k) ? 1 : 0 };\n          });"
    new_map_end = "_art: /^art gallery painting/.test(k) ? 1 : 0 };\n          }).filter(Boolean);"
    if old_map_end not in text:
        die("search.js index map close not found")
    text = text.replace(old_map_end, new_map_end, 1)

    old_go = """      var hashAt = target.indexOf('#');
      if (hashAt >= 0 && target.slice(0, hashAt) === location.pathname + location.search) {"""
    new_go = """      var hashAt = target.indexOf('#');
      var targetPath = hashAt >= 0 ? target.slice(0, hashAt) : target;
      try {
        if (/^https?:\\/\\//i.test(targetPath)) {
          var parsed = new URL(targetPath);
          if (parsed.origin === location.origin) targetPath = parsed.pathname + parsed.search;
        }
      } catch (ignore) {}
      if (hashAt >= 0 && (targetPath === location.pathname + location.search || targetPath === location.pathname)) {"""
    if old_go not in text:
        die("search.js go() hash matcher not found")
    text = text.replace(old_go, new_go, 1)
    return text


def leftover_problems(root: Path) -> list[str]:
    problems: list[str] = []
    skip_dirs = {".git", ".github", "scripts"}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [name for name in dirnames if name not in skip_dirs]
        for name in filenames:
            path = Path(dirpath) / name
            if path.suffix.lower() not in {".html", ".js", ".css", ".json", ".txt", ".md"}:
                continue
            if path.name in {"README.md"}:
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
            rel = path.relative_to(root).as_posix()
            if path.name != "search.js" and "joshfreeman.org/danubia" in text:
                problems.append(f"{rel}: still points at joshfreeman.org/danubia")
            if 'href="/us/"' in text or "href='/us/'" in text:
                problems.append(f"{rel}: still links to /us/")
            if 'href="/danubia' in text:
                problems.append(f"{rel}: still uses /danubia path")
            if 'class="home-btn" href="/"' in text:
                problems.append(f"{rel}: Home still uses /")
            if "url.pathname = '/danubia/'" in text:
                problems.append(f"{rel}: share URL still uses /danubia/")
            if path.name == "search.js" and "var INDEX_URL = '/search-index.json';" in text:
                problems.append("search.js: still loads /search-index.json from this host")
            if path.suffix.lower() in {".html", ".md"}:
                for marker in REMOVED_URL_MARKERS:
                    if marker in text:
                        problems.append(f"{rel}: still contains removed destination {marker}")
                        break
            if path.name == "search.js":
                if "US_PAGE" in text or "withUnitedStates" in text:
                    problems.append("search.js: still injects the United States page")
                if "return 'https://diamond.joshfreeman.org/" in text:
                    problems.append("search.js: still rewrites United States results to diamond.joshfreeman.org")
            if path.suffix.lower() == ".html" and (
                "Diamond’s eastern" in text
                or "eastern city of the Diamond" in text
                or "Five-Pillar" in text
                or "Eastern Governance" in text
            ):
                problems.append(f"{rel}: still uses Diamond / Five-Pillar framing")
    return problems


def write_pages_files(root: Path) -> None:
    (root / "CNAME").write_text(f"{SITE_HOST}\n", encoding="utf-8")
    (root / ".nojekyll").write_text("", encoding="utf-8")


def sync(source: Path) -> None:
    danubia = source / "danubia"
    search_js = source / "search.js"
    if not danubia.is_dir():
        die(f"missing {danubia}")
    if not (danubia / "index.html").is_file():
        die(f"missing {danubia / 'index.html'}")
    if not search_js.is_file():
        die(f"missing {search_js}")

    clear_generated(ROOT)
    for item in danubia.iterdir():
        dest = ROOT / item.name
        if item.is_dir():
            copy_tree(item, dest)
        else:
            shutil.copy2(item, dest)
    shutil.copy2(search_js, ROOT / "search.js")

    for html in [ROOT / "index.html", ROOT / "parliament" / "index.html"]:
        html.write_text(rewrite_html(html.read_text(encoding="utf-8")), encoding="utf-8")

    search_path = ROOT / "search.js"
    search_path.write_text(rewrite_search_js(search_path.read_text(encoding="utf-8")), encoding="utf-8")
    write_pages_files(ROOT)

    problems = leftover_problems(ROOT)
    if problems:
        die("link fixes incomplete:\n  " + "\n  ".join(problems))
    print(f"Synced Danubia from {danubia} into {ROOT}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--source",
        type=Path,
        required=True,
        help="Checkout of joshfreeman0/joshfreeman0.github.io",
    )
    args = parser.parse_args()
    sync(args.source.resolve())


if __name__ == "__main__":
    main()
