#!/usr/bin/env python3
"""Exercise only the documented local Markdown recipe on disposable fixtures."""
import hashlib
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest

import prepare_web_capture


class MarkdownPreservationTests(unittest.TestCase):
    def test_recipe_preserves_original_bytes_and_adds_only_derived_metadata(self):
        playbook = Path(__file__).resolve().parents[1] / "references/ingest_sources.md"
        section = playbook.read_text().split("## Plain Markdown and Text Files", 1)[1].split("\n---", 1)[0]
        recipe = re.search(r"```sh\n(.*?)```", section, re.DOTALL).group(1)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            originals = {
                "plain note.md": b"# Original\n\nNo frontmatter.\n",
                "existing.md": b"---\nsource: original\n---\n\nOriginal body.\n",
            }
            for name, body in originals.items():
                (root / name).write_bytes(body)
            hashes = {name: hashlib.sha256(body).hexdigest() for name, body in originals.items()}
            environment = {**os.environ, "capture_dir": str(root)}
            subprocess.run(["bash", "-e", "-c", recipe], env=environment, check=True, timeout=10)
            for name, expected in hashes.items():
                self.assertEqual(hashlib.sha256((root / name).read_bytes()).hexdigest(), expected)
            derived = list(root.glob("derived.*"))
            self.assertEqual(len(derived), 1)
            self.assertEqual((derived[0] / "existing.md").read_bytes(), originals["existing.md"])
            self.assertTrue((derived[0] / "plain note.md").read_bytes().endswith(originals["plain note.md"]))
            self.assertTrue((derived[0] / "plain note.md").read_bytes().startswith(b"---\nsource: import\n"))


class WebContextTests(unittest.TestCase):
    def test_existing_relative_base_uses_redirect_effective_url(self):
        original = '<html><head><base href="../assets/"></head><body><a href="x">X</a></body></html>'
        result = prepare_web_capture.prepare_html(original, 'https://example.com/redirected/page')
        self.assertIn('<head><base href="https://example.com/assets/"><base href="../assets/">', result)
        self.assertIn('<a href="x">X</a>', result)

    def test_parser_ignores_head_tags_in_comments_and_escapes_context(self):
        original = '<!-- <head> --><html>\n<head data-x=">">\n</head><body>Body</body></html>'
        result = prepare_web_capture.prepare_html(original, 'https://example.com/page?a=1&b=2')
        self.assertIn('<head data-x=">"><base href="https://example.com/page?a=1&amp;b=2">', result)
        self.assertTrue(result.startswith('<!-- <head> -->'))

    def test_missing_head_and_html_fragment_receive_context(self):
        for source in ['<html><body>Body</body></html>', '<p>Body</p>']:
            with self.subTest(source=source):
                result = prepare_web_capture.prepare_html(source, 'https://example.com/page')
                self.assertIn('<head><base href="https://example.com/page"></head>', result)

    def test_inert_template_base_and_head_do_not_override_document_context(self):
        source = '<html><head><template><head><base href="https://wrong.example/"></head></template></head><body>Body</body></html>'
        result = prepare_web_capture.prepare_html(source, 'https://example.com/page')
        self.assertTrue(result.startswith('<html><head><base href="https://example.com/page">'))
        self.assertIn('<base href="https://wrong.example/">', result)

    def test_bulk_recipe_keeps_colliding_urls_in_distinct_captures(self):
        playbook = Path(__file__).resolve().parents[1] / 'references/ingest_sources.md'
        section = playbook.read_text().split('## Web URLs', 1)[1]
        block = re.search(r'```sh\n(.*?)```', section, re.DOTALL).group(1)
        recipe = block.split('# Multiple URLs from a list file', 1)[1]
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory); binary = root / 'bin'; binary.mkdir()
            captures = root / 'captures'; captures.mkdir()
            urls = ['https://example.com/a/b', 'https://example.com/a-b']
            (captures / 'pending-urls.txt').write_text('\n'.join(urls) + '\n')
            curl = binary / 'curl'
            curl.write_text('#!/usr/bin/env python3\nimport sys\nfrom pathlib import Path\na=sys.argv[1:]\nu=a[a.index("--location")+1]\nPath(a[a.index("-o")+1]).write_text("<html><head></head><body>"+u+"</body></html>")\nprint(u,end="")\n')
            defuddle = binary / 'defuddle'
            defuddle.write_text('#!/usr/bin/env python3\nimport sys\nfrom pathlib import Path\na=sys.argv[1:]\nPath(a[a.index("-o")+1]).write_bytes(Path(a[1]).read_bytes())\n')
            for tool in [curl, defuddle]:
                tool.chmod(0o755)
            environment = {**os.environ, 'PATH': str(binary) + os.pathsep + os.environ['PATH'],
                           'capture_dir': str(captures), 'ingestion_skill_dir': str(playbook.parents[1])}
            subprocess.run(['bash', '-e', '-c', recipe], env=environment, check=True, timeout=10)
            originals = list(captures.glob('web.*/capture.original.html'))
            self.assertEqual(len(originals), 2)
            self.assertEqual({p.with_name('capture.effective-url.txt').read_text() for p in originals}, set(urls))
            for original in originals:
                effective = original.with_name('capture.effective-url.txt').read_text()
                self.assertEqual(original.read_text(), '<html><head></head><body>' + effective + '</body></html>')
                context = original.with_name('capture.context.html')
                self.assertIn('<base href="' + effective + '">', context.read_text())
                self.assertEqual(original.with_name('capture.md').read_bytes(), context.read_bytes())

    def test_non_web_or_credential_context_is_rejected(self):
        for url in ['file:///etc/passwd', 'https://user:secret@example.com/page']:
            with self.subTest(url=url), self.assertRaises(ValueError):
                prepare_web_capture.prepare_html('<p>Body</p>', url)

    def test_cli_keeps_raw_bytes_and_refuses_overwrite(self):
        helper = Path(prepare_web_capture.__file__)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            original = root / 'original.html'; effective = root / 'effective-url.txt'; derived = root / 'context.html'
            raw = b'<html>\r\n<head></head><body>Original</body></html>'
            original.write_bytes(raw); effective.write_text('https://example.com/page')
            command = [sys.executable, '-B', str(helper), str(original), str(effective), str(derived)]
            subprocess.run(command, check=True, capture_output=True, timeout=10)
            self.assertEqual(original.read_bytes(), raw)
            before = derived.read_bytes()
            result = subprocess.run(command, capture_output=True, timeout=10)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(derived.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
