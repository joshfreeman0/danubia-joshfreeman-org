#!/usr/bin/env python3
"""Copy Danubia from joshfreeman0.github.io and reapply danubia.joshfreeman.org link fixes."""

from __future__ import annotations

import argparse
import os
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE_HOST = "danubia.joshfreeman.org"
SITE_ORIGIN = f"https://{SITE_HOST}"
MAIN_ORIGIN = "https://joshfreeman.org"
DIAMOND_ORIGIN = "https://diamond.joshfreeman.org"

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
    ("/us/", f"{DIAMOND_ORIGIN}/"),
    ("/vr/", f"{MAIN_ORIGIN}/vr/"),
    ("/map/", f"{MAIN_ORIGIN}/map/"),
    ("/magdeburg/", f"{MAIN_ORIGIN}/magdeburg/"),
    ("/nordia/", f"{MAIN_ORIGIN}/nordia/"),
    ("/governance/", f"{MAIN_ORIGIN}/governance/"),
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
    text = text.replace(f"{MAIN_ORIGIN}/danubia/", f"{SITE_ORIGIN}/")
    text = text.replace(f"{MAIN_ORIGIN}/danubia", SITE_ORIGIN)
    text = rewrite_root_relative(text)
    text = text.replace("url.host = 'joshfreeman.org';", f"url.host = '{SITE_HOST}';")
    text = text.replace('url.host = "joshfreeman.org";', f'url.host = "{SITE_HOST}";')
    text = text.replace("url.pathname = '/danubia/';", "url.pathname = '/';")
    text = text.replace('url.pathname = "/danubia/";', 'url.pathname = "/";')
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
            "    url: '/us/',",
            "    url: 'https://diamond.joshfreeman.org/',",
        ),
        (
            "      if (arr[i] && (arr[i].url === '/us/' || arr[i].url === '/us')) {",
            "      if (arr[i] && (arr[i].url === '/us/' || arr[i].url === '/us' || arr[i].url === 'https://diamond.joshfreeman.org/' || arr[i].url === 'https://joshfreeman.org/us/')) {",
        ),
        (
            "      if (US_QUERY[q] && (e.url === '/us/' || e.url === '/us')) score += 400;",
            "      if (US_QUERY[q] && (e.url === '/us/' || e.url === '/us' || e.url === 'https://diamond.joshfreeman.org/' || e.url === 'https://joshfreeman.org/us/')) score += 400;",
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

    helper = """
  function rewriteResultUrl(url) {
    url = String(url || '');
    if (/^https?:\\/\\//i.test(url)) {
      if (url.indexOf('https://joshfreeman.org/danubia/') === 0) return url.replace('https://joshfreeman.org/danubia', '');
      if (url === 'https://joshfreeman.org/danubia') return '/';
      if (url === 'https://joshfreeman.org/us' || url.indexOf('https://joshfreeman.org/us/') === 0 || url.indexOf('https://joshfreeman.org/us#') === 0) {
        return 'https://diamond.joshfreeman.org/' + url.replace(/^https:\\/\\/joshfreeman\\.org\\/us\\/?/, '');
      }
      return url;
    }
    if (url === '/us' || url === '/us/' || url.indexOf('/us/') === 0 || url.indexOf('/us#') === 0) {
      return 'https://diamond.joshfreeman.org/' + url.replace(/^\\/us\\/?/, '');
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
    new_map = "            var rewritten = rewriteResultUrl(e.url);\n            return { title: e.title, url: rewritten, category: e.category || 'Page', excerpt: e.excerpt || '', _t: t, _k: k, _x: x, _tw: words(t), _kw: words(k), _depth: rewritten.indexOf('#') >= 0 ? 1 : 0, _art: /^art gallery painting/.test(k) ? 1 : 0 };"
    if old_map not in text:
        die("search.js index map line not found")
    text = text.replace(old_map, new_map, 1)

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
                problems.append(f"{rel}: Diamond link still uses /us/")
            if 'href="/danubia' in text:
                problems.append(f"{rel}: still uses /danubia path")
            if 'class="home-btn" href="/"' in text:
                problems.append(f"{rel}: Home still uses /")
            if "url.pathname = '/danubia/'" in text:
                problems.append(f"{rel}: share URL still uses /danubia/")
            if path.name == "search.js" and "var INDEX_URL = '/search-index.json';" in text:
                problems.append("search.js: still loads /search-index.json from this host")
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
