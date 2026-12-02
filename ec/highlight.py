"""Pewarnaan sintaks Easy Code untuk terminal (ANSI)."""
import os
import re
import sys

STYLES = {
    "keyword": "1;35",   # tebal, ungu
    "string": "32",      # hijau
    "comment": "2;37",   # redup
    "number": "33",      # kuning
    "const": "36",       # cyan
    "func": "1;34",      # tebal, biru
    "error": "1;31",     # tebal, merah
    "path": "36",
    "dim": "2",
}

_LOGIC = {
    "en": {"and", "or", "not", "in", "elif"},
    "id": {"dan", "atau", "bukan", "di"},
}

_TOKEN = re.compile(
    r"""(?P<string>"(?:\\.|[^"\\])*"?|'(?:\\.|[^'\\])*'?)"""
    r"""|(?P<comment>//.*$)"""
    r"""|(?P<number>\b\d+(?:\.\d+)?\b)"""
    r"""|(?P<word>[^\W\d]\w*)"""
)
_ANSI = re.compile(r"\x1b\[[0-9;]*m")
_win_ready = False


def use_color(stream=None):
    """Warna aktif bila terminal interaktif (hormati NO_COLOR / FORCE_COLOR)."""
    global _win_ready
    stream = stream or sys.stderr
    if os.environ.get("NO_COLOR"):
        return False
    if os.environ.get("FORCE_COLOR"):
        return True
    ok = hasattr(stream, "isatty") and stream.isatty()
    if ok and sys.platform == "win32" and not _win_ready:
        os.system("")          # mengaktifkan ANSI di konsol Windows 10+
        _win_ready = True
    return ok


def paint(text, style, color=True):
    if not color or not text:
        return text
    return "\x1b[%sm%s\x1b[0m" % (STYLES[style], text)


def strip_ansi(text):
    return _ANSI.sub("", text)


def highlight_line(line, lang, color=True):
    """Kembalikan satu baris source dengan warna sintaks."""
    if not color or not line.strip():
        return line
    stripped = line.lstrip()
    indent = line[: len(line) - len(stripped)]

    note_words = {k for k, v in lang.stmt.items() if v == "note"}
    m = re.match(r"(\w+)(\s|$)", stripped)
    if m and m.group(1) in note_words:
        return indent + paint(stripped, "comment")

    keywords = set(lang.stmt) | _LOGIC[lang.code]
    consts = {k for k, v in lang.expr.items() if v in ("True", "False", "None")}
    fc_words = {k for k, v in lang.stmt.items() if v == "fc"}

    out, pos, expect_func = [], 0, False
    for tok in _TOKEN.finditer(line):
        out.append(line[pos: tok.start()])
        kind, text = tok.lastgroup, tok.group()
        if kind == "word":
            if expect_func:
                out.append(paint(text, "func"))
                expect_func = False
            elif text in keywords:
                out.append(paint(text, "keyword"))
                expect_func = text in fc_words
            elif text in consts:
                out.append(paint(text, "const"))
            else:
                out.append(text)
        else:
            out.append(paint(text, kind))
        pos = tok.end()
    out.append(line[pos:])
    return "".join(out)
