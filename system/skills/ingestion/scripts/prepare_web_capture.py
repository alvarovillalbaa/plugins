#!/usr/bin/env python3
"""Add URL context to a separate HTML derivative; never rewrite the raw capture."""
import argparse
from html import escape
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.parse import urljoin, urlsplit


def prepare_html(text: str, effective_url: str) -> str:
    def checked_url(value: str) -> str:
        parsed = urlsplit(value)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc or parsed.username or parsed.password:
            raise ValueError("URL context must be an HTTP(S) URL without embedded credentials")
        return value

    effective_url = checked_url(effective_url.strip())
    line_offsets = [0] + [match.end() for match in re.finditer('\n', text)]

    class ContextParser(HTMLParser):
        head_end = None
        html_end = None
        base_href = None
        template_depth = 0

        def handle_starttag(self, tag, attrs):
            if tag == "template":
                self.template_depth += 1
                return
            if self.template_depth:
                return
            line, column = self.getpos()
            end = line_offsets[line - 1] + column + len(self.get_starttag_text())
            if tag == "head" and self.head_end is None:
                self.head_end = end
            if tag == "html" and self.html_end is None:
                self.html_end = end
            if tag == "base" and self.base_href is None:
                self.base_href = next((value for key, value in attrs if key == "href" and value is not None), None)

        def handle_endtag(self, tag):
            if tag == "template" and self.template_depth:
                self.template_depth -= 1

    parser = ContextParser(convert_charrefs=True)
    parser.feed(text); parser.close()
    base_url = checked_url(urljoin(effective_url, parser.base_href or ""))
    base = '<base href="' + escape(base_url, quote=True) + '">'
    if parser.head_end is not None:
        return text[:parser.head_end] + base + text[parser.head_end:]
    if parser.html_end is not None:
        return text[:parser.html_end] + '<head>' + base + '</head>' + text[parser.html_end:]
    return '<html><head>' + base + '</head><body>' + text + '</body></html>'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("effective_url_file", type=Path)
    parser.add_argument("derived", type=Path)
    args = parser.parse_args()
    if args.original.resolve() == args.derived.resolve():
        parser.error("Original and derivative must be different files")
    try:
        html = prepare_html(args.original.read_bytes().decode("utf-8"), args.effective_url_file.read_text())
        with args.derived.open('x', encoding='utf-8') as output:
            output.write(html)
    except (OSError, ValueError, UnicodeError) as error:
        parser.error(f"Cannot prepare URL context ({type(error).__name__}); original retained")


if __name__ == "__main__":
    main()
