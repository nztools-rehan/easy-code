"""Runtime Easy Code: eksekusi file .ec / .ecid, `ec appear`, `ec list`."""
import ast
import functools
import glob
import os
import re
import sys
import traceback

from .errors import ECError
from .highlight import highlight_line, paint, use_color
from .keywords import LANGS, lang_for_path
from .transpiler import transpile

EC_EXTS = (".ec", ".ecid")
_loaded = {}


# ------------------------------------------------------------ fungsi bantu
def fmt(value, lang):
    if value is True:
        return lang.true_s
    if value is False:
        return lang.false_s
    if value is None:
        return lang.none_s
    if isinstance(value, (list, tuple)):
        return "[" + ", ".join(_fmt_inner(v, lang) for v in value) + "]"
    if isinstance(value, dict):
        return "{" + ", ".join(
            "%s: %s" % (_fmt_inner(k, lang), _fmt_inner(v, lang))
            for k, v in value.items()) + "}"
    return str(value)


def _fmt_inner(value, lang):
    return repr(value) if isinstance(value, str) else fmt(value, lang)


def _show(lang, *args):
    print(" ".join(fmt(a, lang) for a in args))


def _auto(text):
    """Ubah teks jadi angka/boolean bila memungkinkan."""
    s = text.strip()
    for conv in (int, float):
        try:
            return conv(s)
        except ValueError:
            pass
    return s


def _ask(prompt=""):
    prompt = str(prompt)
    if prompt and not prompt.endswith((" ", "\n")):
        prompt += " "
    try:
        return _auto(input(prompt))
    except EOFError:
        return ""


def _use(target, caller_globals):
    lang = caller_globals.get("__ec_lang__") or LANGS["en"]
    if not str(target).lower().endswith(EC_EXTS):
        raise ECError(lang.t("err_use_ext"))
    base = caller_globals.get("__ec_dir__", os.getcwd())
    path = os.path.abspath(os.path.join(base, target))
    if not os.path.isfile(path):
        raise ECError(lang.t("err_file", path=target))
    ns = _loaded.get(path)
    if ns is None:
        code, _res = _compile_file(path)
        ns = make_namespace(path)
        _loaded[path] = ns
        exec(code, ns)
    for key, value in ns.items():
        if not key.startswith("__"):
            caller_globals[key] = value


def make_namespace(path):
    lang = lang_for_path(path)
    return {
        "__name__": "__main__",
        "__file__": path,
        "__ec_dir__": os.path.dirname(path),
        "__ec_lang__": lang,
        "__ec_show": functools.partial(_show, lang),
        "__ec_ask": _ask,
        "__ec_use": _use,
    }


def _read(path):
    lang = lang_for_path(path)
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except OSError:
        raise ECError(lang.t("err_file", path=path))


def _compile_file(path):
    lang = lang_for_path(path)
    source = _read(path)
    try:
        result = transpile(source, lang.code)
    except ECError as exc:
        exc.file = path
        raise
    try:
        code = compile(result.code, path, "exec")
    except SyntaxError as exc:
        hint = lang.t("hint_indent") if isinstance(exc, IndentationError) else None
        raise ECError(lang.t("err_syntax"), line=exc.lineno, file=path, hint=hint)
    return code, result


# ------------------------------------------------------------ pelaporan error
def _ec_frames(tb):
    """Semua frame yang berasal dari file .ec/.ecid: [(file, baris, nama_fungsi)]."""
    return [(f.filename, f.lineno, f.name)
            for f in traceback.extract_tb(tb)
            if f.filename.lower().endswith(EC_EXTS)]


def _last_ec_frame(tb):
    frames = _ec_frames(tb)
    return (frames[-1][0], frames[-1][1]) if frames else None


def _undefined_name(exc):
    name = getattr(exc, "name", None)
    if not name:
        m = re.search(r"name '(\w+)' is not defined", str(exc))
        name = m.group(1) if m else "?"
    return name


def _explain(exc, lang):
    if isinstance(exc, NameError):
        return lang.t("err_name", name=_undefined_name(exc))
    if isinstance(exc, ZeroDivisionError):
        return lang.t("err_zero")
    if isinstance(exc, TypeError):
        return lang.t("err_type", detail=str(exc))
    return "%s: %s" % (type(exc).__name__, exc)


def display_path(path):
    """Path relatif bila di bawah folder aktif (bisa diklik di terminal/editor)."""
    try:
        rel = os.path.relpath(path)
    except ValueError:
        return path
    return path if rel.startswith("..") else rel


def _read_lines(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read().splitlines()
    except OSError:
        return []


def _snippet(file, line, lang, color, caret=None, before=2, after=1):
    lines = _read_lines(file)
    if not lines or line > len(lines):
        return []
    lo, hi = max(1, line - before), min(len(lines), line + after)
    width = len(str(hi))
    out = []
    for n in range(lo, hi + 1):
        text = lines[n - 1].expandtabs(4)
        here = n == line
        marker = paint(">", "error", color) if here else " "
        num = str(n).rjust(width)
        num = paint(num, "error", color) if here else paint(num, "dim", color)
        out.append(" %s %s %s %s" % (marker, num, paint("|", "dim", color),
                                     highlight_line(text, lang, color)))
        if here and caret:
            col, length = caret
            out.append(" " * (width + 4) + paint("|", "dim", color) + " "
                       + " " * col + paint("^" * max(1, length), "error", color))
    return out


def _find_caret(file, line, name):
    lines = _read_lines(file)
    if not name or name == "?" or line > len(lines):
        return None
    text = lines[line - 1].expandtabs(4)
    m = re.search(r"(?<!\w)%s(?!\w)" % re.escape(name), text)
    return (m.start(), len(name)) if m else None


def format_error(exc, lang, color=False):
    """Susun laporan error: pesan, file:baris, cuplikan kode, dan jejak pemanggilan."""
    file = line = hint = None
    if isinstance(exc, ECError):
        message, line, file, hint = exc.message, exc.line, exc.file, exc.hint
    else:
        message = _explain(exc, lang)

    frames = _ec_frames(exc.__traceback__)
    if (line is None or file is None) and frames:
        file = file or frames[-1][0]
        line = line or frames[-1][1]

    out = ["%s %s" % (paint(lang.t("err_header") + ":", "error", color),
                      paint(message, "error", color))]
    if file and line:
        out.append("  %s %s:%s" % (paint("-->", "dim", color),
                                   paint(display_path(file), "path", color), line))
        caret = _find_caret(file, line, _undefined_name(exc)) \
            if isinstance(exc, NameError) else None
        snippet = _snippet(file, line, lang, color, caret)
        if snippet:
            out.append("")
            out.extend(snippet)
    if hint:
        out.append("")
        out.append(hint)

    trace = [f for f in frames if (f[0], f[1]) != (file, line)]
    if trace:
        out.append("")
        out.append(lang.t("trace"))
        for f_file, f_line, f_name in reversed(trace):
            where = "" if f_name == "<module>" else "  (%s)" % f_name
            out.append("  %s:%s%s" % (display_path(f_file), f_line, where))
    return "\n".join(out)


def _report(exc, lang):
    color = use_color(sys.stderr)
    print(format_error(exc, lang, color), file=sys.stderr)


# ------------------------------------------------------------ API publik
def run_file(path):
    """Jalankan file .ec / .ecid. Mengembalikan exit code."""
    path = os.path.abspath(path)
    lang = lang_for_path(path)
    _loaded.clear()
    try:
        code, _res = _compile_file(path)
        ns = make_namespace(path)
        _loaded[path] = ns
        exec(code, ns)
        return 0
    except KeyboardInterrupt:
        print()
        return 130
    except Exception as exc:  # noqa: BLE001 - dilaporkan dengan ramah
        _report(exc, lang)
        return 1


def list_functions(path):
    path = os.path.abspath(path)
    lang = lang_for_path(path)
    try:
        _code, result = _compile_file(path)
    except ECError as exc:
        _report(exc, lang)
        return 1
    if not result.functions:
        print(lang.t("err_fc_none"))
        return 0
    kinds = {"command": ("command", "perintah"), "function": ("function", "fungsi")}
    width = max(len(f.name + "(" + f.params + ")") for f in result.functions)
    for f in result.functions:
        sig = "%s(%s)" % (f.name, f.params)
        kind = kinds[f.kind][0 if lang.code == "en" else 1]
        extra = '  "%s"' % f.preview if f.kind == "command" else ""
        print(("  %-*s  %-9s%s" % (width, sig, kind, extra)).rstrip())
    return 0


def _function_names(path):
    try:
        return [f.name for f in _compile_file(path)[1].functions]
    except ECError:
        return []


def find_function_file(name, search_dir=None):
    """Cari file .ec/.ecid di folder aktif yang memuat fc `name`."""
    base = search_dir or os.getcwd()
    candidates = [os.path.join(base, "main.ec"), os.path.join(base, "main.ecid")]
    for ext in ("*.ec", "*.ecid"):
        candidates += sorted(glob.glob(os.path.join(base, ext)))
    seen = []
    available = []
    for path in candidates:
        if path in seen or not os.path.isfile(path):
            continue
        seen.append(path)
        names = _function_names(path)
        available += names
        if name in names:
            return path, available
    return None, available


def appear(name, path=None, args=None):
    """`ec appear <fc>`: jalankan hanya satu fc tanpa menjalankan seluruh program."""
    args = [_auto(a) for a in (args or [])]
    if path is None:
        path, available = find_function_file(name)
        lang = lang_for_path(path) if path else LANGS["en"]
        if path is None:
            msg = lang.t("err_fc_missing", name=name,
                         available=", ".join(sorted(set(available))) or lang.t("err_fc_none"))
            print(msg, file=sys.stderr)
            return 1
    path = os.path.abspath(path)
    lang = lang_for_path(path)
    _loaded.clear()
    try:
        source = _read(path)
        result = transpile(source, lang.code)
        names = [f.name for f in result.functions]
        if name not in names:
            raise ECError(lang.t("err_fc_missing", name=name,
                                 available=", ".join(names) or lang.t("err_fc_none")))
        tree = ast.parse(result.code, filename=path)
        tree.body = [
            n for n in tree.body
            if isinstance(n, ast.FunctionDef)
            or (isinstance(n, ast.Assign) and isinstance(n.value, ast.Constant))
        ]
        code = compile(tree, path, "exec")
        ns = make_namespace(path)
        exec(code, ns)
        value = ns[name](*args)
        if value is not None:
            _show(lang, value)
        return 0
    except KeyboardInterrupt:
        print()
        return 130
    except SyntaxError as exc:
        _report(ECError(lang.t("err_syntax"), line=exc.lineno, file=path), lang)
        return 1
    except Exception as exc:  # noqa: BLE001
        if isinstance(exc, ECError) and exc.file is None:
            exc.file = None
        _report(exc, lang)
        return 1
