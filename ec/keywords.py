"""Kamus kata kunci Easy Code: .ec (Inggris) dan .ecid (Indonesia).

Kedua varian memiliki struktur logika yang identik. Setiap kata kunci
dipetakan ke satu nama kanonik (mis. "show") sehingga transpiler cukup
memiliki satu jalur logika.
"""
import re

MESSAGES = {
    "en": {
        "err_line": "Error on line {line} ({file}):",
        "err_syntax": "Something is written incorrectly here.",
        "hint_indent": "Hint: lines inside a block (after if / fc / repeat / ...) must be indented.",
        "err_name": "'{name}' does not exist yet. Create it first with: set {name} = ...",
        "err_zero": "Cannot divide by zero.",
        "err_type": "These values cannot be combined this way ({detail}).",
        "err_fixed": "'{name}' is fixed (fix) and cannot be changed.",
        "err_fix_syntax": "Use: fix name = value",
        "err_set_syntax": "Use: set name = value",
        "err_use_syntax": 'Use: use "file.ec"',
        "err_use_ext": "Only .ec and .ecid files can be imported with use.",
        "err_fc_syntax": 'Use: fc name(params)   or   fc name("command")',
        "err_cond": "This needs a condition.",
        "err_each": "Use: each item in list",
        "err_repeat": "Use: repeat 5",
        "err_command": "A command-function can only hold simple commands (show, call, give, set, fix, ask, use).",
        "err_file": "File not found: {path}",
        "err_fc_missing": "Function '{name}' was not found. Available: {available}",
        "err_fc_none": "(none)",
        "err_header": "Error",
        "trace": "Called from:",
    },
    "id": {
        "err_line": "Error di baris {line} ({file}):",
        "err_syntax": "Ada penulisan yang kurang tepat di sini.",
        "hint_indent": "Petunjuk: isi blok (setelah jika / fc / ulangi / ...) harus menjorok ke dalam.",
        "err_name": "'{name}' belum ada. Buat dulu dengan: atur {name} = ...",
        "err_zero": "Tidak bisa membagi dengan nol.",
        "err_type": "Nilai-nilai ini tidak bisa digabung seperti itu ({detail}).",
        "err_fixed": "'{name}' bersifat tetap dan tidak bisa diubah.",
        "err_fix_syntax": "Gunakan: tetap nama = nilai",
        "err_set_syntax": "Gunakan: atur nama = nilai",
        "err_use_syntax": 'Gunakan: pakai "file.ecid"',
        "err_use_ext": "Hanya file .ec dan .ecid yang bisa diimpor dengan pakai.",
        "err_fc_syntax": 'Gunakan: fc nama(parameter)   atau   fc nama("perintah")',
        "err_cond": "Bagian ini butuh kondisi.",
        "err_each": "Gunakan: setiap item di daftar",
        "err_repeat": "Gunakan: ulangi 5",
        "err_command": "Command-function hanya boleh berisi perintah sederhana (tampilkan, panggil, beri, atur, tetap, tanya, pakai).",
        "err_file": "File tidak ditemukan: {path}",
        "err_fc_missing": "Fungsi '{name}' tidak ditemukan. Yang tersedia: {available}",
        "err_fc_none": "(tidak ada)",
        "err_header": "Error",
        "trace": "Dipanggil dari:",
    },
}


class Lang:
    def __init__(self, code, ext, stmt, expr, elif_re, each_re, true_s, false_s, none_s):
        self.code = code
        self.ext = ext
        self.stmt = stmt          # kata kunci awal baris -> nama kanonik
        self.expr = expr          # kata di dalam ekspresi -> padanan Python
        self.elif_re = elif_re
        self.each_re = each_re
        self.true_s = true_s
        self.false_s = false_s
        self.none_s = none_s
        self.msgs = MESSAGES[code]

    def t(self, key, **kw):
        return self.msgs[key].format(**kw)


EN = Lang(
    code="en",
    ext=".ec",
    stmt={
        "show": "show", "ask": "ask", "note": "note", "use": "use",
        "fc": "fc", "call": "call", "give": "give",
        "set": "set", "fix": "fix",
        "if": "if", "else": "else",
        "repeat": "repeat", "while": "while", "each": "each",
        "stop": "stop", "skip": "skip",
    },
    expr={
        "true": "True", "false": "False", "empty": "None",
        "ask": "__ec_ask", "call": "",
    },
    elif_re=re.compile(r"^elif\b"),
    each_re=re.compile(r"^(\w+(?:\s*,\s*\w+)*)\s+in\s+(.+)$"),
    true_s="true", false_s="false", none_s="empty",
)

ID = Lang(
    code="id",
    ext=".ecid",
    stmt={
        "tampilkan": "show", "tanya": "ask", "catatan": "note", "pakai": "use",
        "fc": "fc", "fungsi": "fc", "panggil": "call", "beri": "give",
        "atur": "set", "tetap": "fix",
        "jika": "if", "lainnya": "else",
        "ulangi": "repeat", "selama": "while", "setiap": "each",
        "henti": "stop", "lewati": "skip",
    },
    expr={
        "benar": "True", "salah": "False", "kosong": "None",
        "tanya": "__ec_ask", "panggil": "",
        "dan": "and", "atau": "or", "bukan": "not", "di": "in",
    },
    elif_re=re.compile(r"^atau\s+jika\b"),
    each_re=re.compile(r"^(\w+(?:\s*,\s*\w+)*)\s+di\s+(.+)$"),
    true_s="benar", false_s="salah", none_s="kosong",
)

LANGS = {"en": EN, "id": ID}


def lang_for_path(path):
    return ID if str(path).lower().endswith(".ecid") else EN
