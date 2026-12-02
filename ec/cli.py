"""Antarmuka terminal `ec`."""
import os
import sys

from . import __version__
from . import runners, runtime

HELP = """\
ec %s - Easy Code: bahasa pemrograman ramah pemula & all-in-one runtime

PENGGUNAAN / USAGE
  ec run <file>                Jalankan file / run a file      (alias: ec jalankan <file>)
  ec appear <fc> [args...]     Jalankan satu fc saja           (alias: ec munculkan <fc>)
       opsi: -f <file>         tentukan file (default: cari di folder ini)
  ec list <file>               Daftar fc dalam file            (alias: ec daftar <file>)
  ec highlight <file>          Tampilkan file berwarna       (alias: ec warna <file>)
  ec version                   Tampilkan versi
  ec help                      Bantuan ini

FILE YANG DIDUKUNG / SUPPORTED FILES
  Native : .ec  .ecid
  Multi  : %s

CONTOH / EXAMPLES
  ec run examples/halo.ecid
  ec appear dunia
  ec list examples/fungsi.ec
""" % (__version__, "  ".join(runners.supported_extensions()))

RUN = ("run", "jalankan")
APPEAR = ("appear", "munculkan")
LIST = ("list", "daftar")
HIGHLIGHT = ("highlight", "warna")


def cmd_run(rest):
    if not rest:
        print("Usage: ec run <file>", file=sys.stderr)
        return 1
    path, args = rest[0], rest[1:]
    ext = os.path.splitext(path)[1].lower()
    if ext in runtime.EC_EXTS:
        if not os.path.isfile(path):
            print("File tidak ditemukan / File not found: %s" % path, file=sys.stderr)
            return 1
        return runtime.run_file(path)
    if ext in runners.RUNNERS:
        return runners.run_external(path, args)
    print("Ekstensi tidak didukung / unsupported extension: %r" % ext, file=sys.stderr)
    print("Didukung: .ec .ecid %s" % " ".join(runners.supported_extensions()),
          file=sys.stderr)
    return 1


def cmd_appear(rest):
    name, file, args = None, None, []
    i = 0
    while i < len(rest):
        if rest[i] in ("-f", "--file") and i + 1 < len(rest):
            file = rest[i + 1]
            i += 2
            continue
        if name is None:
            name = rest[i]
        else:
            args.append(rest[i])
        i += 1
    if not name:
        print("Usage: ec appear <function_name> [-f file] [args...]", file=sys.stderr)
        return 1
    return runtime.appear(name, file, args)


def cmd_list(rest):
    if not rest:
        print("Usage: ec list <file>", file=sys.stderr)
        return 1
    return runtime.list_functions(rest[0])


def cmd_highlight(rest):
    from .highlight import highlight_line, use_color
    from .keywords import lang_for_path
    if not rest:
        print("Usage: ec highlight <file>", file=sys.stderr)
        return 1
    try:
        with open(rest[0], encoding="utf-8") as fh:
            lines = fh.read().splitlines()
    except OSError:
        print("File tidak ditemukan / File not found: %s" % rest[0], file=sys.stderr)
        return 1
    lang, color = lang_for_path(rest[0]), use_color(sys.stdout)
    for line in lines:
        print(highlight_line(line, lang, color))
    return 0


def main(argv=None):
    argv = sys.argv[1:] if argv is None else list(argv)
    if not argv or argv[0] in ("help", "bantuan", "-h", "--help"):
        print(HELP)
        return 0
    cmd, rest = argv[0], argv[1:]
    if cmd in ("version", "versi", "-v", "--version"):
        print("ec %s" % __version__)
        return 0
    if cmd in RUN:
        return cmd_run(rest)
    if cmd in APPEAR:
        return cmd_appear(rest)
    if cmd in LIST:
        return cmd_list(rest)
    if cmd in HIGHLIGHT:
        return cmd_highlight(rest)
    if os.path.isfile(cmd):          # jalan pintas: `ec file.ec`
        return cmd_run(argv)
    print("Perintah tidak dikenal / unknown command: %s\n" % cmd, file=sys.stderr)
    print(HELP, file=sys.stderr)
    return 1
