from __future__ import annotations

import io
import json
import shutil
import subprocess
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from naru.cli import main
from naru.config import ConfigError, load_config

PROJECT = Path(__file__).resolve().parents[1]


class SearchBuildTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "site"
        self.posts = self.root / "content" / "posts"
        self.posts.mkdir(parents=True)
        self.configure()

    def configure(self, extra="search: true\n"):
        (self.root / "naru.yml").write_text(
            "site_name: Test\nsite_origin: https://example.com\n" + extra,
            encoding="utf-8",
        )

    def post(self, slug="example", body="본문", metadata="", title="작업 계획"):
        path = self.posts / f"{slug}.md"
        path.write_text(
            f"---\ntitle: '{title}'\nnav_title: 문서\nslug: {slug}\n"
            "description: 설명\npublished_date: 2020-01-01\n"
            "updated_date: 2020-01-01\ntags: []\n"
            f"{metadata}---\n{body}\n",
            encoding="utf-8",
        )
        return path

    def build(self, *args):
        with redirect_stdout(io.StringIO()):
            result = main([
                "build", "--site-root", str(self.root), "--output", "_site", *args,
            ])
        self.assertEqual(result, 0)
        return self.root / "_site"

    def entries(self, output):
        page = (output / "search" / "index.html").read_text(encoding="utf-8")
        data = page.split('id="search-data" type="application/json">', 1)[1]
        return json.loads(data.split("</script>", 1)[0])

    def assert_collision(self):
        error_log = io.StringIO()
        with redirect_stderr(error_log), self.assertRaises(SystemExit) as error:
            self.build()
        self.assertEqual(error.exception.code, 2)
        self.assertIn("conflicts", error_log.getvalue())

    def test_optional_boolean_preserves_existing_site_and_search_page(self):
        self.configure("")
        self.assertFalse(load_config(self.root / "naru.yml")["search"])
        pages = self.root / "content" / "pages"
        pages.mkdir()
        source = self.post(slug="search")
        source.rename(pages / "search.md")
        output = self.build()
        page = (output / "search" / "index.html").read_text(encoding="utf-8")
        self.assertIn("본문", page)
        self.assertNotIn('id="search-data"', page)
        home = (output / "index.html").read_text("utf-8")
        self.assertNotIn('class="site-search"', home)
        self.assertFalse((output / "assets" / "naru-search.js").exists())
        for value in ("yes", "1", "null", "[]"):
            # YAML yes is a boolean; quote it to exercise a string value.
            self.configure(f"search: '{value}'\n")
            with self.assertRaisesRegex(ConfigError, "search must be true or false"):
                load_config(self.root / "naru.yml")

    def test_published_text_urls_and_inputs_preserved(self):
        source = self.post(
            body="범위는 작게 유지합니다. Git 변경을 확인합니다.\n\n"
                 "한**글**본문\n\n<script>doNotIndex()</script>",
        )
        self.post(slug="draft", body="비공개초안", metadata="draft: true\n")
        future = self.post(slug="future", body="미래문서")
        future.write_text(
            future.read_text(encoding="utf-8").replace("2020-01-01", "2999-01-01"),
            encoding="utf-8",
        )
        before = source.read_bytes()
        output = self.build("--base-url", "/team")
        entries = self.entries(output)
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]["url"], "/team/posts/example/")
        self.assertIn("Git 변경", entries[0]["text"])
        self.assertIn("한글본문", entries[0]["text"])
        self.assertNotIn("doNotIndex", entries[0]["text"])
        self.assertEqual(before, source.read_bytes())
        search = (output / "search" / "index.html").read_text(encoding="utf-8")
        self.assertIn('/team/assets/naru-search.js?v=', search)
        self.assertIn("https://example.com/team/search/", search)
        output = self.build("--include-drafts", "--include-future")
        self.assertEqual(len(self.entries(output)), 3)

    def test_navigation_search_submits_to_site_search_from_nested_pages(self):
        self.post()
        output = self.build("--base-url", "/team")
        for folder in (output, output / "posts", output / "posts" / "example"):
            with self.subTest(folder=folder):
                html = (folder / "index.html").read_text("utf-8")
                nav = html.split("<nav", 1)[1].split("</nav>", 1)[0]
                self.assertIn('action="/team/search/" method="get"', nav)
                self.assertIn('type="search" name="q"', nav)
                self.assertIn('type="submit"', nav)

    def test_search_data_escapes_script_terminator_and_title(self):
        title = '</script><script>alert("title")</script>'
        self.post(title=title, body="본문 &amp; <b>강조</b>")
        output = self.build()
        entries = self.entries(output)
        self.assertEqual(entries[0]["title"], title)
        self.assertEqual(entries[0]["text"], "본문 & 강조")
        page = (output / "search" / "index.html").read_text(encoding="utf-8")
        self.assertNotIn(title, page)

    def test_rebuild_and_disabling_remove_searchable_content(self):
        source = self.post(body="이전고유본문")
        output = self.build()
        self.assertIn("이전고유본문", self.entries(output)[0]["text"])
        source.write_text(
            source.read_text(encoding="utf-8").replace("이전고유본문", "새고유본문"),
            encoding="utf-8",
        )
        output = self.build()
        self.assertEqual(self.entries(output)[0]["text"], "새고유본문")
        self.configure("search: false\n")
        output = self.build()
        self.assertFalse((output / "search" / "index.html").exists())
        for path in output.rglob("*"):
            if path.is_file() and path.suffix in {".json", ".js"}:
                self.assertNotIn("이전고유본문", path.read_text(encoding="utf-8"))

    def test_output_collision_keeps_previous_output_and_user_source(self):
        self.post()
        output = self.build()
        previous = (output / "index.html").read_bytes()
        for relative in ("search/index.html", "assets/naru-search.js"):
            with self.subTest(relative=relative):
                path = self.root / "static" / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("USER SOURCE", encoding="utf-8")
                self.assert_collision()
                self.assertEqual(path.read_text(encoding="utf-8"), "USER SOURCE")
                self.assertEqual((output / "index.html").read_bytes(), previous)
                path.unlink()

    def test_search_page_conflicts_with_existing_page_without_overwriting(self):
        source = self.post(slug="search")
        pages = self.root / "content" / "pages"
        pages.mkdir()
        source.rename(pages / source.name)
        self.assert_collision()

    def test_existing_template_override_and_new_search_override(self):
        self.post()
        templates = self.root / "templates"
        templates.mkdir()
        (templates / "template_post.html").write_text(
            "<h1>{{ TITLE }}</h1>{{ CONTENT_HTML }}", encoding="utf-8",
        )
        output = self.build()
        post = (output / "posts" / "example" / "index.html").read_text(
            encoding="utf-8",
        )
        self.assertIn("<h1>작업 계획</h1>", post)
        (templates / "template_search.html").write_text(
            "SEARCH OVERRIDE: {{ entries | length }}", encoding="utf-8",
        )
        output = self.build()
        self.assertEqual(
            (output / "search" / "index.html").read_text(encoding="utf-8"),
            "SEARCH OVERRIDE: 1",
        )

    def test_unused_search_template_ignored_when_search_disabled(self):
        source = self.post()
        before = source.read_bytes()
        templates = self.root / "templates"
        templates.mkdir()
        template = templates / "template_search.html"
        template.write_text("{% if %}", encoding="utf-8")
        for setting in ("", "search: false\n"):
            with self.subTest(setting=setting):
                self.configure(setting)
                output = self.build()
                self.assertTrue((output / "posts" / "example" / "index.html").is_file())
                self.assertFalse((output / "search" / "index.html").exists())
                self.assertEqual(source.read_bytes(), before)
                self.assertEqual(template.read_text(encoding="utf-8"), "{% if %}")

    def test_invalid_search_template_rejected_when_enabled(self):
        self.post()
        output = self.build()
        previous = (output / "index.html").read_bytes()
        templates = self.root / "templates"
        templates.mkdir()
        (templates / "template_search.html").write_text("{% if %}", encoding="utf-8")
        error_log = io.StringIO()
        with redirect_stderr(error_log), self.assertRaises(SystemExit) as error:
            self.build()
        self.assertEqual(error.exception.code, 2)
        self.assertIn("template_search.html", error_log.getvalue())
        self.assertIn("template error", error_log.getvalue())
        self.assertEqual((output / "index.html").read_bytes(), previous)

    def test_explicit_search_include_checked_when_search_disabled(self):
        self.post()
        self.configure("")
        output = self.build()
        previous = (output / "index.html").read_bytes()
        templates = self.root / "templates"
        templates.mkdir()
        (templates / "template_search.html").write_text("{% if %}", encoding="utf-8")
        (templates / "partial_head.html").write_text(
            '{% include "template_search.html" %}', encoding="utf-8",
        )
        for setting in ("", "search: false\n"):
            with self.subTest(setting=setting):
                self.configure(setting)
                error_log = io.StringIO()
                with redirect_stderr(error_log), self.assertRaises(SystemExit) as error:
                    self.build()
                self.assertEqual(error.exception.code, 2)
                self.assertIn("template_search.html", error_log.getvalue())
                self.assertIn("template error", error_log.getvalue())
                self.assertEqual((output / "index.html").read_bytes(), previous)


@unittest.skipUnless(shutil.which("node"), "Node.js required for search script checks")
class SearchScriptTests(unittest.TestCase):
    def test_actual_script_matching_and_load_failure(self):
        script = PROJECT / "src" / "naru" / "defaults" / "search.js"
        # Import the distributed module itself; do not reimplement its algorithm.
        test = r'''
import { readFileSync } from 'node:fs';
import assert from 'node:assert/strict';
const source = readFileSync(process.argv[1], 'utf8');
const {findSearchEntries, initializeSearch} = await import(
  'data:text/javascript;base64,' + Buffer.from(source).toString('base64')
);
const entries = [
  {title: '작업 계획',
   text: '범위는 작게 유지합니다. Git 변경을 확인합니다.', url: '/a/'},
  {title: '검토 기준', text: '완료 근거를 확인합니다.', url: '/b/'}
];
const queries = [
  '계획', '범위는 작게', 'Git', 'git', '  계획  ', '계획'.normalize('NFD')
];
for (const query of queries) {
  assert.deepEqual(findSearchEntries(entries, query).map(e => e.url), ['/a/']);
}
for (const query of ['', '   ', '없는검색어', '범위는  작게', '작게 범위는']) {
  assert.deepEqual(findSearchEntries(entries, query), []);
}
function node() {
  return {textContent: '', value: '', children: [], handlers: {},
    addEventListener(event, fn) { this.handlers[event] = fn; },
    replaceChildren() { this.children = []; },
    append(child) { this.children.push(child); }};
}
const ids = [
  'search-form','search-query','search-status','search-results','search-data'
];
const nodes = Object.fromEntries(ids.map(id => [id,node()]));
nodes['search-data'].textContent = JSON.stringify(entries);
const root = {getElementById(id) {return nodes[id];}, createElement() {return node();}};
initializeSearch(root);
assert.match(nodes['search-status'].textContent, /검색어를 입력/);
nodes['search-query'].value = '계획';
nodes['search-query'].handlers.input();
assert.equal(nodes['search-results'].children[0].children[0].href, '/a/');
assert.equal(nodes['search-results'].children[0].children[0].textContent, '작업 계획');
nodes['search-query'].value = '없는검색어';
nodes['search-form'].handlers.submit({preventDefault(){}});
assert.match(nodes['search-status'].textContent, /검색 결과가 없/);
root.location = {search: '?' + new URLSearchParams({q: '작업 계획'})};
initializeSearch(root);
assert.equal(nodes['search-query'].value, '작업 계획');
assert.equal(nodes['search-results'].children[0].children[0].href, '/a/');
root.location.search = '?q=Git%2B%26';
initializeSearch(root);
assert.equal(nodes['search-query'].value, 'Git+&');
assert.equal(nodes['search-results'].children.length, 0);
for (const bad of ['{broken', '{}', '[null]', '[{"title":1}]']) {
  nodes['search-data'].textContent = bad;
  initializeSearch(root);
  assert.equal(nodes['search-query'].disabled, true);
  assert.match(nodes['search-status'].textContent, /검색 데이터를 읽을 수 없/);
}
'''
        result = subprocess.run(
            [shutil.which("node"), "--input-type=module", "-e", test, str(script)],
            capture_output=True, text=True, encoding="utf-8", check=False,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
