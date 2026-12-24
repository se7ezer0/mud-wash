#!/usr/bin/env python3
"""Validate the repository's index.html."""

from html.parser import HTMLParser
from pathlib import Path


INDEX_PATH = Path(__file__).resolve().parent.parent / "index.html"
REQUIRED_TEXT = "在MUD裡面被上沖下洗"


class ExternalScriptParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.has_external_script = False

    def handle_starttag(self, tag, attrs):
        if tag.lower() != "script":
            return
        for name, value in attrs:
            if name.lower() == "src" and value and value.lstrip().lower().startswith(
                ("http://", "https://")
            ):
                self.has_external_script = True

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)


def report(name, passed, reason):
    print(f"{'PASS' if passed else 'FAIL'}: {name} - {reason}")
    return passed


def main():
    exists = INDEX_PATH.is_file()
    results = [
        report("index.html exists", exists, "file found" if exists else "file not found")
    ]

    content = ""
    readable = False
    if exists:
        try:
            content = INDEX_PATH.read_text(encoding="utf-8")
            readable = True
        except (OSError, UnicodeError):
            pass

    nonempty = readable and bool(content)
    results.append(
        report(
            "index.html is not empty",
            nonempty,
            "file has content" if nonempty else "file is empty or unreadable",
        )
    )

    contains_required_text = readable and REQUIRED_TEXT in content
    results.append(
        report(
            "required text is present",
            contains_required_text,
            "exact text found" if contains_required_text else "exact text not found",
        )
    )

    parser = ExternalScriptParser()
    if readable:
        parser.feed(content)
    no_external_script = readable and not parser.has_external_script
    results.append(
        report(
            "no external scripts",
            no_external_script,
            "no HTTP(S) script src found"
            if no_external_script
            else "HTTP(S) script src found or file unreadable",
        )
    )

    return 0 if all(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
