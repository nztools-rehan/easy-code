import contextlib
import io
import os
import tempfile
import unittest

from ec import runtime
from ec.errors import ECError
from ec.transpiler import transpile


def run_source(source, ext=".ec", extra_files=None):
    """Tulis source ke file sementara, jalankan, kembalikan (exit_code, stdout, stderr)."""
    with tempfile.TemporaryDirectory() as tmp:
        for name, content in (extra_files or {}).items():
            with open(os.path.join(tmp, name), "w", encoding="utf-8") as fh:
                fh.write(content)
        path = os.path.join(tmp, "main" + ext)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(source)
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = runtime.run_file(path)
        return code, out.getvalue(), err.getvalue()


class BasicTests(unittest.TestCase):
    def test_show_en(self):
        code, out, _ = run_source('show "Hello"\nshow 1, true, empty\n')
        self.assertEqual((code, out), (0, "Hello\n1 true empty\n"))

    def test_show_id(self):
        code, out, _ = run_source(
            'tampilkan "Halo"\ntampilkan 1, benar, kosong\n', ".ecid")
        self.assertEqual((code, out), (0, "Halo\n1 benar kosong\n"))

    def test_bareword_show(self):
        _, out, _ = run_source("show hello world\n")
        self.assertEqual(out, "hello world\n")

    def test_comments(self):
        _, out, _ = run_source('note hi\nshow "a" // komentar\n// baris\n')
        self.assertEqual(out, "a\n")

    def test_comment_marker_inside_string(self):
        _, out, _ = run_source('show "http://x.com"\n')
        self.assertEqual(out, "http://x.com\n")

    def test_set_fix(self):
        _, out, _ = run_source("set a = 2\na = a + 1\nfix b = 5\nshow a, b\n")
        self.assertEqual(out, "3 5\n")

    def test_fix_cannot_change(self):
        code, _, err = run_source("fix v = 1\nv = 2\n")
        self.assertEqual(code, 1)
        self.assertIn(":2", err)
        self.assertIn("fixed", err)

    def test_fix_cannot_change_id(self):
        code, _, err = run_source("tetap v = 1\natur v = 2\n", ".ecid")
        self.assertEqual(code, 1)
        self.assertIn(":2", err)


class LogicTests(unittest.TestCase):
    def test_if_elif_else_en(self):
        src = ("set n = 5\nif n > 10\n    show \"big\"\n"
               "elif n > 3 and not n == 4\n    show \"mid\"\nelse\n    show \"small\"\n")
        self.assertEqual(run_source(src)[1], "mid\n")

    def test_if_elif_else_id(self):
        src = ("atur n = 2\njika n > 10\n    tampilkan \"besar\"\n"
               "atau jika n > 3 atau n == 2\n    tampilkan \"sedang\"\n"
               "lainnya\n    tampilkan \"kecil\"\n")
        self.assertEqual(run_source(src, ".ecid")[1], "sedang\n")

    def test_optional_colon(self):
        self.assertEqual(run_source("if true:\n    show 1\n")[1], "1\n")

    def test_loops(self):
        src = ("repeat 2\n    show \"r\"\n"
               "each x in [1, 2, 3]\n    if x == 2\n        skip\n    show x\n"
               "set i = 0\nwhile true\n    i = i + 1\n    if i > 2\n        stop\n")
        self.assertEqual(run_source(src)[1], "r\nr\n1\n3\n")

    def test_loops_id(self):
        src = "setiap x di [1, 2]\n    tampilkan x\nulangi 2\n    tampilkan \"u\"\n"
        self.assertEqual(run_source(src, ".ecid")[1], "1\n2\nu\nu\n")


class FunctionTests(unittest.TestCase):
    def test_function_and_give(self):
        src = "fc add(a, b)\n    give a + b\nshow call add(1, 2)\ncall add(1, 1)\n"
        self.assertEqual(run_source(src)[1], "3\n")

    def test_command_function(self):
        src = 'fc world("hello_world")\nfc code1("show hello world")\ncall world()\ncall code1()\n'
        self.assertEqual(run_source(src)[1], "hello_world\nhello world\n")

    def test_command_function_id(self):
        src = 'fc dunia("halo_dunia")\nfc kode1("tampilkan halo dunia")\npanggil dunia()\npanggil kode1()\n'
        self.assertEqual(run_source(src, ".ecid")[1], "halo_dunia\nhalo dunia\n")

    def test_command_multiple(self):
        src = 'fc x("set a = 2; show a")\ncall x()\n'
        self.assertEqual(run_source(src)[1], "2\n")

    def test_list_metadata(self):
        res = transpile('fc a("show hi")\nfc b(x, y)\n    give x\n', "en")
        self.assertEqual([(f.name, f.kind, f.params) for f in res.functions],
                         [("a", "command", ""), ("b", "function", "x, y")])


class ModuleTests(unittest.TestCase):
    def test_use(self):
        code, out, _ = run_source(
            'use "tool.ec"\nshow twice(4)\n',
            extra_files={"tool.ec": "fc twice(n)\n    give n * 2\n"})
        self.assertEqual((code, out), (0, "8\n"))

    def test_use_missing(self):
        code, _, err = run_source('use "none.ec"\n')
        self.assertEqual(code, 1)
        self.assertIn("not found", err)


class AppearTests(unittest.TestCase):
    def test_appear_runs_only_function(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "p.ec")
            with open(path, "w") as fh:
                fh.write('show "TOP LEVEL"\nfc code1("show hi")\nfc add(a, b)\n    give a + b\n')
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(runtime.appear("code1", path), 0)
                self.assertEqual(runtime.appear("add", path, ["2", "3"]), 0)
            self.assertEqual(out.getvalue(), "hi\n5\n")

    def test_appear_unknown(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "p.ec")
            with open(path, "w") as fh:
                fh.write('fc a("show 1")\n')
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                self.assertEqual(runtime.appear("zzz", path), 1)
            self.assertIn("zzz", err.getvalue())


class ErrorTests(unittest.TestCase):
    def test_unknown_name(self):
        code, _, err = run_source("show nope\n")
        self.assertEqual(code, 1)
        self.assertIn("main.ec:1", err)

    def test_zero_division_id(self):
        code, _, err = run_source("tampilkan 1 / 0\n", ".ecid")
        self.assertEqual(code, 1)
        self.assertIn("nol", err)

    def test_missing_indent(self):
        code, _, err = run_source("if true\nshow 1\n")
        self.assertEqual(code, 1)
        self.assertIn("indented", err)

    def test_transpile_error(self):
        with self.assertRaises(ECError):
            transpile("fix\n", "en")


class ErrorReportTests(unittest.TestCase):
    def test_report_has_file_line_snippet_and_caret(self):
        code, _, err = run_source("set a = 1\nshow a + total\nshow 3\n")
        self.assertEqual(code, 1)
        self.assertIn("main.ec:2", err)
        self.assertIn("> 2 | show a + total", err)
        self.assertIn("^^^^^", err)

    def test_report_call_stack(self):
        src = "fc f()\n    show nope\nfc g()\n    call f()\ncall g()\n"
        _, _, err = run_source(src)
        self.assertIn("Called from:", err)
        self.assertIn("main.ec:4", err)
        self.assertIn("main.ec:5", err)

    def test_error_in_used_file_points_to_that_file(self):
        _, _, err = run_source(
            'use "bad.ec"\ncall boom()\n',
            extra_files={"bad.ec": "fc boom()\n    give 1 / 0\n"})
        self.assertIn("bad.ec:2", err)

    def test_no_ansi_when_not_a_terminal(self):
        _, _, err = run_source("show nope\n")
        self.assertNotIn("\x1b[", err)


class HighlightTests(unittest.TestCase):
    def test_roundtrip_and_colors(self):
        from ec.highlight import highlight_line, strip_ansi
        from ec.keywords import EN, ID
        for lang, line in ((EN, 'fc greet(n)    show "hi", 3, true // x'),
                           (ID, 'jika umur >= 17 dan benar   tampilkan "a"'),
                           (EN, "note ini komentar")):
            colored = highlight_line(line, lang, True)
            self.assertIn("\x1b[", colored)
            self.assertEqual(strip_ansi(colored), line)
            self.assertEqual(highlight_line(line, lang, False), line)

    def test_token_styles(self):
        from ec.highlight import highlight_line, STYLES
        from ec.keywords import EN
        out = highlight_line('fc add(a)', EN, True)
        self.assertIn("\x1b[%sm" % STYLES["keyword"] + "fc", out)
        self.assertIn("\x1b[%sm" % STYLES["func"] + "add", out)

    def test_string_with_slashes_is_not_comment(self):
        from ec.highlight import highlight_line, STYLES
        from ec.keywords import EN
        out = highlight_line('show "http://x"', EN, True)
        self.assertNotIn("\x1b[%sm//" % STYLES["comment"], out)


class GrammarTests(unittest.TestCase):
    def test_grammar_in_sync_with_keywords(self):
        import json
        import sys
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        sys.path.insert(0, os.path.join(root, "tools"))
        import gen_grammar
        from ec.keywords import EN, ID
        for lang, fname in ((EN, "ec"), (ID, "ecid")):
            path = os.path.join(root, "editors", "vscode", "syntaxes",
                                fname + ".tmLanguage.json")
            with open(path, encoding="utf-8") as fh:
                committed = json.load(fh)
            expected = gen_grammar.build(lang)
            if lang.code == "en":
                expected["scopeName"] = "source.ec"
            self.assertEqual(committed, expected, "jalankan: python tools/gen_grammar.py")


if __name__ == "__main__":
    unittest.main()
