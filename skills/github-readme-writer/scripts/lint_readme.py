#!/usr/bin/env python3
"""Check a README for problems that do not need judgment. Standard library only.

Errors (exit 1):   no H1, more than one H1, first heading not the H1,
                   unbalanced code fences, unfilled {{TEMPLATE}} tokens,
                   missing relative link or image targets.
Warnings (exit 0): images without alt text, fences without a language,
                   skipped heading levels, more than six badges near the top,
                   hype words from references/writing-style.md, TODO markers,
                   badges for CI services with no matching config, length.

Usage: lint_readme.py README.md [--repo-root DIR] [--readme-dir DIR] [--json]
       lint_readme.py --self-test
"""

from __future__ import annotations

import json
import re
import sys
import tempfile
from pathlib import Path
from urllib.parse import unquote

HYPE = re.compile(
    r"\b(blazing(ly)? fast|lightning[- ]fast|revolutionary|game[- ]?changer|cutting[- ]edge|"
    r"next[- ]generation|seamless(ly)?|effortless(ly)?|world[- ]class|supercharge)\b",
    re.IGNORECASE,
)
FENCE = re.compile(r"^\s*(`{3,}|~{3,})(.*)$")
HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")
MD_LINK = re.compile(r"(!?)\[([^\]]*)\]\((<[^>]+>|[^)\s]+)(?:\s+\"[^\"]*\")?\)")
# The outer link of a linked image, such as a badge: [![alt](img)](TARGET)
LINKED_IMG = re.compile(r"\[!\[[^\]]*\]\([^)\s]+\)\]\(([^)\s]+)\)")
# Reference-style links: [text][label] or [text][], defined by a "[label]: target" line.
REF_USE = re.compile(r"\[([^\]]*)\]\[([^\]]*)\]")
REF_DEF = re.compile(r"^\s{0,3}\[([^\]]+)\]:\s*(<[^>]+>|[^\s>]+)")
# The label alone: a definition may put its destination on the next line.
REF_LABEL = re.compile(r"^\s{0,3}\[([^\]]+)\]:")
MD_IMG = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)")
HTML_IMG = re.compile(r"<img\b[^>]*>", re.IGNORECASE)
TOKEN = re.compile(r"\{\{@?[A-Z][A-Z0-9_|#: .-]*\}\}")  # not Go templates such as {{.ID}}
TODO = re.compile(r"\b(TODO|FIXME|XXX)\b")
BADGE = re.compile(
    r"!\[[^\]]*\]\((https://(img\.shields\.io|github\.com/[^)]+/badge\.svg|[^)]*badge)[^)]*)\)"
)
CI_BADGES = {
    "travis-ci": ".travis.yml",
    "circleci.com": ".circleci",
    "appveyor": "appveyor.yml",
}


def lint(
    text: str, root: Path | None, readme_dir: Path | None = None
) -> tuple[list[str], list[str]]:
    """Lint README text.

    Args:
        text: The README content.
        root: Repository root for links starting with "/", or None to skip link checks.
        readme_dir: Folder of the README, for other relative links (default: root).

    Returns:
        A pair of (errors, warnings), each a list of human-readable messages.
    """
    errors: list[str] = []
    warnings: list[str] = []
    lines = text.splitlines()
    fence: str | None = None
    prose: list[tuple[int, str]] = []

    for n, line in enumerate(lines, 1):
        m = FENCE.match(line)
        if m:
            marker, info = m.group(1), m.group(2).strip()
            if fence is None:
                fence = marker
                if not info:
                    warnings.append(f"line {n}: code fence without a language")
            elif marker[0] == fence[0] and len(marker) >= len(fence) and not info:
                fence = None
            continue
        if fence is None:
            prose.append((n, line))
    if fence is not None:
        errors.append("unbalanced code fence: a block is never closed")

    headings = [
        (n, len(m.group(1)), m.group(2))
        for n, line in prose
        if (m := HEADING.match(line))
    ]
    # Also count an underlined title (a line of ===) and an HTML <h1> as the H1.
    prose_text = dict(prose)
    for n, line in prose:
        prev = prose_text.get(n - 1, "")
        if re.match(r"^\s*=+\s*$", line) and prev.strip() and not prev.lstrip().startswith("#"):
            headings.append((n - 1, 1, prev.strip()))
        elif re.match(r"^\s*<h1\b", line, re.IGNORECASE):
            headings.append((n, 1, line.strip()))
    headings.sort()
    h1s = [h for h in headings if h[1] == 1]
    if not h1s:
        errors.append("no H1: start with '# ProjectName'")
    elif len(h1s) > 1:
        errors.append(f"{len(h1s)} H1 headings: use one, then H2 for sections")
    if headings and headings[0][1] != 1:
        errors.append(f"line {headings[0][0]}: the first heading is not the H1")
    for (_, prev, _), (n, level, title) in zip(headings, headings[1:]):  # noqa: RUF007 (pairwise needs Python 3.10)
        if level > prev + 1:
            warnings.append(
                f"line {n}: heading level jumps from H{prev} to H{level} ('{title}')"
            )

    top_badges = sum(len(BADGE.findall(line)) for n, line in prose if n <= 25)
    if top_badges > 6:
        warnings.append(
            f"{top_badges} badges near the top: keep six or fewer real ones"
        )

    # Template tokens are checked everywhere: code blocks, fence info, and inline code.
    for n, line in enumerate(lines, 1):
        if t := TOKEN.search(line):
            errors.append(f"line {n}: unfilled template token {t.group(0)}")

    ref_defs = {
        " ".join(m.group(1).lower().split())
        for _, line in prose
        if (m := REF_LABEL.match(line))
    }
    for n, line in prose:
        clean = re.sub(r"`[^`]*`", "", line)
        for text_, label in REF_USE.findall(clean):
            if " ".join((label or text_).lower().split()) not in ref_defs:
                errors.append(f"line {n}: reference link [{label or text_}] has no definition")
        if TODO.search(clean):
            warnings.append(
                f"line {n}: {TODO.search(clean).group(1)} marker left in the README"
            )
        if m := HYPE.search(clean):
            warnings.append(
                f"line {n}: hype word '{m.group(0)}': replace it with a specific fact"
            )
        for tag in HTML_IMG.findall(clean):
            # alt="" is allowed: writing-style.md marks decorative images that way
            if not re.search(r"(?<![\w-])alt\s*=", tag, re.IGNORECASE):
                warnings.append(f"line {n}: <img> without alt text")
        html_srcs = [m.group(1) for tag in HTML_IMG.findall(clean)
                     if (m := re.search(r"(?<![\w-])src\s*=\s*[\"']([^\"']+)", tag, re.IGNORECASE))]
        links = MD_LINK.findall(clean) + [("", "link", t) for t in LINKED_IMG.findall(clean)]
        links += [("", "img", s) for s in html_srcs]
        if (d := REF_DEF.match(clean)) and not d.group(1).startswith("^"):  # [^1]: is a footnote
            links.append(("", "ref", d.group(2)))
        for alt, target in MD_IMG.findall(clean):
            if not alt.strip():
                warnings.append(f"line {n}: image without alt text ({target})")
        for _, _, target in links:
            target = target.strip("<>")  # [a](<my file.md>) is a valid destination
            for host, config in CI_BADGES.items():
                if host in target and root is not None and not (root / config).exists():
                    warnings.append(
                        f"line {n}: {host} badge but no {config} in the repository"
                    )
            if root is None or re.match(r"^[a-z][a-z0-9+.-]*:|^#|^//", target):
                continue
            path = unquote(re.split(r"[?#]", target, maxsplit=1)[0])
            # A leading "/" is relative to the repository root; others to the README's folder.
            base = root if path.startswith("/") else (readme_dir or root)
            if path and not (base / path.lstrip("/")).exists():
                errors.append(f"line {n}: relative target not found: {target}")

    if len(lines) > 400:
        warnings.append(
            f"{len(lines)} lines: consider moving reference material to docs/ or a site"
        )
    if len(text.encode()) > 500 * 1024:
        errors.append("over 500 KiB: GitHub truncates the rendered README")
    return errors, warnings


def self_test() -> None:
    """Run built-in assertions against small fixtures and print a confirmation."""
    good = "# Name\n\nOne line.\n\n## Install\n\n```bash\npip install x\n```\n"
    assert lint(good, None) == ([], []), lint(good, None)
    bad = "## Start\n# A\n# B\n![](x.png)\n```\nno lang\n{{TOKEN}} blazing fast\n"
    errors, warnings = lint(bad, None)
    assert any("2 H1" in e for e in errors) and any(
        "first heading" in e for e in errors
    )
    assert any("unbalanced" in e for e in errors)
    assert any("alt text" in w for w in warnings) and any(
        "without a language" in w for w in warnings
    )
    text = "# T\n\n{{NAME}} and blazing fast\n"
    errors, warnings = lint(text, None)
    assert any("{{NAME}}" in e for e in errors) and any(
        "blazing fast" in w for w in warnings
    )
    _, warnings = lint('# T\n\nOne line.\n\n<img src="x.png" alt="">\n', None)
    assert not any("alt text" in w for w in warnings), warnings
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp)
        (repo / "docs").mkdir()
        (repo / "docs" / "guide.md").write_text("x")
        (repo / "my file.md").write_text("x")
        (repo / "logo.png").write_text("x")
        links = "# T\n\nOne line.\n\n[a](/docs/guide.md) [b](my%20file.md) ![c](logo.png?raw=true)\n"
        assert lint(links, repo, repo) == ([], []), lint(links, repo, repo)
        assert lint('# T\n\nOne line.\n\n```bash\ndocker ps --format "{{.ID}}"\n```\n', None) == ([], [])
        token = "# T\n\nOne line.\n\n```{{SHELL_LANGUAGE}}\n{{INSTALL_COMMAND}}\n```\n\nSet `{{OPTION}}`.\n"
        assert len(lint(token, None)[0]) == 3, lint(token, None)
        for title in ("Name\n====\n\nOne line.\n", '<h1 align="center">Name</h1>\n\nOne line.\n'):
            assert lint(title, None)[0] == [], (title, lint(title, None))
        empty = "# T\n\nOne line.\n\n[![](https://img.shields.io/x)](https://x.org)\n"
        assert any("alt text" in w for w in lint(empty, repo, repo)[1]), lint(empty, repo, repo)
        badge = "# T\n\nOne line.\n\n[![License](https://img.shields.io/x)](NOPE)\n"
        assert any("NOPE" in e for e in lint(badge, repo, repo)[0]), lint(badge, repo, repo)
        refs = "# T\n\nOne line.\n\n[a][g] [Guide][] [b][missing]\n\n[g]: /docs/guide.md\n[guide]: NOPE.md\n"
        errs = lint(refs, repo, repo)[0]
        assert len(errs) == 2 and any("[missing]" in e for e in errs) and any("NOPE.md" in e for e in errs), errs
        angle = "# T\n\nOne line.\n\n[a](<my file.md>) [b](<no file.md>) [c][s]\n\n[s]: <my file.md>\n"
        errs = lint(angle, repo, repo)[0]
        assert len(errs) == 1 and "no file.md" in errs[0], errs
        html = '# T\n\nOne line.\n\n<img src="logo.png" alt="Logo"> <img alt="x" src="nope.png">\n'
        errs = lint(html, repo, repo)[0]
        assert len(errs) == 1 and "nope.png" in errs[0], errs
        nextline = "# T\n\nOne line.\n\n[Link][ref]\n\n[ref]:\n  https://example.com/\n"
        assert lint(nextline, repo, repo) == ([], []), lint(nextline, repo, repo)
        note = "# T\n\nOne line.[^1]\n\n[^1]: This is the note.\n"
        assert lint(note, repo, repo) == ([], []), lint(note, repo, repo)
        nested = "# T\n\nOne line.\n\n[a](guide.md)\n"
        assert lint(nested, repo, repo / "docs") == ([], []), lint(nested, repo, repo / "docs")
    print("self-test passed")


def main(argv: list[str]) -> int:
    """Run the linter from the command line.

    Args:
        argv: Command-line arguments without the program name.

    Returns:
        The process exit code: 0 clean or warnings only, 1 errors, 2 bad usage.
    """
    if "--self-test" in argv:
        self_test()
        return 0
    value_of = {i + 1 for i, a in enumerate(argv) if a in ("--repo-root", "--readme-dir")}
    if any(i >= len(argv) or argv[i].startswith("--") for i in value_of):
        print("--repo-root and --readme-dir need a directory", file=sys.stderr)
        return 2
    args = [a for i, a in enumerate(argv) if not a.startswith("--") and i not in value_of]
    if not args:
        print(__doc__.strip().splitlines()[-2].strip(), file=sys.stderr)
        return 2
    readme = Path(args[0])
    if "--repo-root" in argv:
        root = Path(argv[argv.index("--repo-root") + 1])
    else:
        # Default to the enclosing git repository, so "/LICENSE" resolves from .github/README.md.
        root = next((d for d in [readme.resolve().parent, *readme.resolve().parents] if (d / ".git").exists()), readme.parent)
    readme_dir = (
        root / argv[argv.index("--readme-dir") + 1] if "--readme-dir" in argv else readme.parent
    )
    errors, warnings = lint(readme.read_text(encoding="utf-8"), root, readme_dir)
    if "--json" in argv:
        print(json.dumps({"errors": errors, "warnings": warnings}, indent=2))
    else:
        for e in errors:
            print(f"ERROR   {e}")
        for w in warnings:
            print(f"WARNING {w}")
        print(f"{len(errors)} error(s), {len(warnings)} warning(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
