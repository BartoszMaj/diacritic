#!/usr/bin/env python3
"""Check a user manual for broken links, missing images, outside files, and leftovers."""
import argparse
import os
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

IMAGE_TYPES = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg"}
# Attributes that make the browser load a file. A link the reader clicks is not one.
LOADS = {"img": ["src", "srcset"], "script": ["src"], "link": ["href"], "iframe": ["src"],
         "source": ["src", "srcset"], "video": ["src", "poster"], "audio": ["src"],
         "embed": ["src"], "object": ["data"], "image": ["href", "xlink:href"]}
LOCAL_ADDRESS = re.compile(r"\b(?:localhost|127\.0\.0\.1|0\.0\.0\.0)\b|\[::1\]", re.I)
CSS_LOAD = re.compile(r"url\(\s*['\"]?([^'\")]+)|@import\s+['\"]([^'\"]+)", re.I)


class Manual(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.links, self.files, self.problems = [], [], [], []
        self.todos, self.todo_tag, self.depth = [], None, 0
        self.in_style = self.in_nav = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        line = self.getpos()[0]
        if attrs.get("id"):
            self.ids.append((attrs["id"], line))
        if self.todo_tag == tag:
            self.depth += 1
        elif self.todo_tag is None and "todo" in (attrs.get("class") or "").split():
            self.todo_tag, self.depth = tag, 1
            self.todos.append([line, ""])
        if tag == "nav":
            self.in_nav = True
        if tag == "style":
            self.in_style = True
        if tag in ("h2", "h3") and not attrs.get("id") and not self.in_nav:
            self.problems.append((line, f"<{tag}> has no id"))
        if tag == "a" and attrs.get("href") is not None:
            self.links.append((attrs["href"], line))
        if tag == "img":
            if not (attrs.get("alt") or "").strip():
                self.problems.append((line, "image has no alt text"))
            if not attrs.get("src"):
                self.problems.append((line, "image has no src"))
        for name in LOADS.get(tag, []):
            value = attrs.get(name)
            if not value:
                continue
            if name == "srcset":
                # A data: address contains commas, so split only at one that ends an entry.
                parts = [part.split()[0] for part in re.split(r",\s+|(?<=\d[wx]),", value) if part.split()]
            else:
                parts = [value]
            self.files += [(part, line) for part in parts]
        self.css(attrs.get("style") or "", line)

    def handle_endtag(self, tag):
        if self.todo_tag == tag:
            self.depth -= 1
            if self.depth == 0:
                self.todo_tag = None
        if tag == "style":
            self.in_style = False
        if tag == "nav":
            self.in_nav = False

    def handle_data(self, data):
        if self.in_style:
            self.css(data, self.getpos()[0])
            return
        if self.todo_tag:
            self.todos[-1][1] += data
        match = LOCAL_ADDRESS.search(data)
        if match:
            line = self.getpos()[0] + data.count("\n", 0, match.start())
            self.problems.append((line, f"address of a local machine: {match.group()}"))

    def css(self, text, line):
        for match in CSS_LOAD.finditer(text):
            self.files.append(((match.group(1) or match.group(2)).strip(), line))


def split(target):
    """Return the parts of an address, or None if it is not a valid one."""
    try:
        return urlsplit(target)
    except ValueError:
        return None


def exact(root, file):
    """True if the file exists with this spelling. Some systems ignore case, others do not."""
    if not file.is_file():
        return False
    while root in file.parents:
        if file.name not in {entry.name for entry in file.parent.iterdir()}:
            return False
        file = file.parent
    return True


def check(path):
    manual = Manual()
    manual.feed(path.read_text(encoding="utf-8"))
    manual.close()
    problems = manual.problems
    root = path.resolve().parent

    seen = set()
    for name, line in manual.ids:
        if name in seen:
            problems.append((line, f'id "{name}" is used more than once'))
        seen.add(name)

    used = set()

    def local(target, line, what):
        file = Path(os.path.normpath(root / unquote(urlsplit(target).path)))
        if exact(root, file):
            used.add(file.resolve())
        else:
            problems.append((line, f"{what} not found: {target}"))

    for target, line in manual.links:
        parts = split(target)
        if parts is None:
            problems.append((line, f"not a valid address: {target}"))
            continue
        if parts.scheme or parts.netloc:
            if LOCAL_ADDRESS.search(parts.netloc):
                problems.append((line, f"link to a local machine: {target}"))
            continue
        if parts.path and unquote(parts.path) != path.name:
            local(target, line, "linked file")
        elif parts.fragment and unquote(parts.fragment) not in seen | {"top"}:
            problems.append((line, f"link to a missing section: {target}"))
        elif not parts.fragment and not parts.path:
            problems.append((line, "link has no target"))

    for target, line in manual.files:
        parts = split(target)
        if parts is None:
            problems.append((line, f"not a valid address: {target}"))
            continue
        if parts.scheme == "data" or target.startswith("#"):
            continue
        if parts.scheme or parts.netloc:
            problems.append((line, f"loads from outside the manual: {target}"))
        elif parts.path.startswith("/"):
            problems.append((line, f"path is not relative: {target}"))
        else:
            local(target, line, "file")

    unused = []
    assets = root / "assets"
    if assets.is_dir():
        unused = sorted(file for file in assets.rglob("*")
                        if file.suffix.lower() in IMAGE_TYPES and file.resolve() not in used)
    todos = [(line, " ".join(text.split())) for line, text in manual.todos]
    return sorted(problems), [str(file.relative_to(root)) for file in unused], todos


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manual", type=Path, help="path to the HTML file")
    path = parser.parse_args().manual
    if not path.is_file():
        sys.exit(f"No such file: {path}")

    try:
        problems, unused, todos = check(path)
    except UnicodeDecodeError:
        sys.exit(f"{path} is not saved as UTF-8")
    for line, text in problems:
        print(f"{path}:{line}: {text}")
    for name in unused:
        print(f"unused screenshot: {name}")
    for line, text in todos:
        print(f"{path}:{line}: still to fill in: {text}")
    if problems or unused:
        print(f"{len(problems)} problem(s), {len(unused)} unused screenshot(s)")
        sys.exit(1)
    print("No problems found.")


if __name__ == "__main__":
    main()
