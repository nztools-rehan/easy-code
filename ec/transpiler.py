"""Transpiler Easy Code (.ec / .ecid) -> Python.

Nomor baris hasil transpile selalu 1:1 dengan file sumber, sehingga pesan
error bisa menunjuk baris yang tepat di file Easy Code milik pengguna.

Blok ditentukan oleh indentasi (menjorok), titik dua di akhir baris opsional.
"""
import ast
import re
from dataclasses import dataclass, field
from typing import List

from .errors import ECError
from .keywords import LANGS

_STRING = re.compile(r'"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'')
_PLACEHOLDER = re.compile(r"\x00(\d+)\x00")
_WORD = re.compile(r"[^\W\d]\w*")
_ASSIGN = re.compile(r"^(\w+)\s*([-+*/%]?=)(?!=)")

# Perintah yang boleh berada di dalam command-function: fc nama("perintah")
SIMPLE = {"show", "call", "give", "set", "fix", "ask", "use"}


def mask(text):
    """Ganti isi string dengan placeholder agar tidak ikut diterjemahkan."""
    strs = []

    def sub(m):
        strs.append(m.group(0))
        return "\x00%d\x00" % (len(strs) - 1)

    return _STRING.sub(sub, text), strs


def unmask(text, strs):
    return _PLACEHOLDER.sub(lambda m: strs[int(m.group(1))], text)


def _strip_colon(text):
    text = text.rstrip()
    if text.endswith(":"):
        text = text[:-1].rstrip()
    return text


@dataclass
class FuncInfo:
    name: str
    kind: str          # "command" atau "function"
    params: str
    line: int
    preview: str = ""


@dataclass
class Result:
    code: str
    functions: List[FuncInfo] = field(default_factory=list)
    lang: str = "en"


class _Transpiler:
    def __init__(self, lang):
        self.lang = lang
        self.fixed = set()
        self.functions = []
        self._cmd_names = None   # nama variabel yang dibuat di dalam command-function

    # ---------------------------------------------------------- ekspresi
    def expr(self, text):
        words = self.lang.expr
        text = _WORD.sub(lambda m: words.get(m.group(0), m.group(0)), text)
        # ask "Nama?"  ->  __ec_ask("Nama?")
        text = re.sub(r"__ec_ask\s+(\x00\d+\x00|[^\W\d]\w*)", r"__ec_ask(\1)", text)
        text = re.sub(r"__ec_ask(?!\w|\s*\()", "__ec_ask()", text)
        return text

    def cond(self, rest, line):
        rest = _strip_colon(rest)
        if not rest:
            raise ECError(self.lang.t("err_cond"), line=line)
        return self.expr(rest)

    def assign_or_expr(self, text, line):
        py = self.expr(text)
        m = _ASSIGN.match(py)
        if m and m.group(1) in self.fixed:
            raise ECError(self.lang.t("err_fixed", name=m.group(1)), line=line)
        return py

    # ---------------------------------------------------------- statement
    def statement(self, text, strs, line, literal=False):
        lang = self.lang

        m = lang.elif_re.match(text)
        if m:
            return "elif %s:" % self.cond(text[m.end():], line)

        m = re.match(r"(\w+)\s*(.*)$", text)
        canon = lang.stmt.get(m.group(1)) if m else None
        if not canon:
            return self.assign_or_expr(text, line)
        rest = m.group(2).strip()

        if canon == "note":
            return ""

        if canon == "show":
            return self._show(rest, strs, literal)

        if canon == "ask":
            return self.expr(text)

        if canon == "use":
            if not re.fullmatch(r"\x00\d+\x00", rest):
                raise ECError(lang.t("err_use_syntax"), line=line)
            return "__ec_use(%s, globals())" % rest

        if canon == "fc":
            return self._fc(rest, strs, line)

        if canon == "call":
            if not rest:
                raise ECError(lang.t("err_cond"), line=line)
            return self.expr(rest)

        if canon == "give":
            return ("return " + self.expr(rest)) if rest else "return"

        if canon == "set":
            if not _ASSIGN.match(rest) and "=" not in rest:
                raise ECError(lang.t("err_set_syntax"), line=line)
            return self.assign_or_expr(rest, line)

        if canon == "fix":
            fm = _ASSIGN.match(rest)
            if not fm or fm.group(2) != "=":
                raise ECError(lang.t("err_fix_syntax"), line=line)
            if fm.group(1) in self.fixed:
                raise ECError(lang.t("err_fixed", name=fm.group(1)), line=line)
            py = self.expr(rest)
            self.fixed.add(fm.group(1))
            return py

        if canon == "if":
            return "if %s:" % self.cond(rest, line)

        if canon == "while":
            return "while %s:" % self.cond(rest, line)

        if canon == "else":
            return "else:"

        if canon == "repeat":
            rest = _strip_colon(rest)
            if not rest:
                raise ECError(lang.t("err_repeat"), line=line)
            return "for _ in range(%s):" % self.expr(rest)

        if canon == "each":
            em = lang.each_re.match(_strip_colon(rest))
            if not em:
                raise ECError(lang.t("err_each"), line=line)
            return "for %s in %s:" % (em.group(1), self.expr(em.group(2)))

        if canon == "stop":
            return "break"
        if canon == "skip":
            return "continue"

        return self.assign_or_expr(text, line)

    def _show(self, rest, strs, literal):
        if not rest:
            return "__ec_show()"
        if (literal and re.fullmatch(r"[^\W\d]\w*", rest)
                and rest not in (self._cmd_names or ())
                and rest not in self.lang.expr):
            # fc kode("show halo") -> "halo" dianggap teks, bukan variabel
            return "__ec_show(%r)" % rest
        py = self.expr(rest)
        try:
            ast.parse("f(%s)" % unmask(py, strs), mode="eval")
        except SyntaxError:
            # "show hello world" -> cetak teks apa adanya
            return "__ec_show(%r)" % unmask(rest, strs)
        return "__ec_show(%s)" % py

    def _fc(self, rest, strs, line):
        lang = self.lang
        rest = _strip_colon(rest)

        # Command-function: fc nama("perintah")
        cm = re.fullmatch(r"(\w+)\s*\(\s*(\x00\d+\x00)\s*\)", rest)
        if cm:
            name = cm.group(1)
            content = ast.literal_eval(strs[int(cm.group(2).strip("\x00"))])
            body = self._command_body(content, line)
            self.functions.append(
                FuncInfo(name, "command", "", line, preview=content))
            return "def %s(): %s" % (name, body)

        fm = re.fullmatch(r"(\w+)\s*(?:\((.*)\))?", rest)
        if not fm:
            raise ECError(lang.t("err_fc_syntax"), line=line)
        name, params = fm.group(1), fm.group(2) or ""
        self.functions.append(
            FuncInfo(name, "function", unmask(params, strs).strip(), line))
        return "def %s(%s):" % (name, self.expr(params))

    def _command_body(self, content, line):
        m, s = mask(content)
        first = re.match(r"\s*(\w+)", m)
        canon = self.lang.stmt.get(first.group(1)) if first else None
        if canon not in SIMPLE:
            # bukan perintah -> dianggap nilai keluaran yang langsung dicetak
            return "__ec_show(%r)" % content
        pieces = []
        self._cmd_names = set()
        for part in m.split(";"):
            part = part.strip()
            if not part:
                continue
            fw = re.match(r"(\w+)", part)
            if not fw or self.lang.stmt.get(fw.group(1)) not in SIMPLE:
                raise ECError(self.lang.t("err_command"), line=line)
            py = self.statement(part, s, line, literal=True)
            am = _ASSIGN.match(py)
            if am:
                self._cmd_names.add(am.group(1))
            pieces.append(unmask(py, s))
        self._cmd_names = None
        return "; ".join(pieces)

    # ---------------------------------------------------------- baris
    def line(self, raw, n):
        raw = raw.expandtabs(4)
        stripped = raw.strip()
        if not stripped:
            return ""
        indent = raw[: len(raw) - len(raw.lstrip())]
        text, strs = mask(stripped)
        cut = text.find("//")
        if cut != -1:
            text = text[:cut]
        text = text.strip()
        if not text:
            return ""
        py = self.statement(text, strs, n)
        if not py:
            return ""
        return indent + unmask(py, strs)


def transpile(source, lang="en"):
    """Terjemahkan source Easy Code menjadi source Python."""
    lang_obj = LANGS[lang]
    t = _Transpiler(lang_obj)
    out = [t.line(raw, i) for i, raw in enumerate(source.splitlines(), 1)]
    return Result("\n".join(out) + "\n", t.functions, lang)
