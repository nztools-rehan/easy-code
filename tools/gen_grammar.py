"""Hasilkan grammar TextMate (VS Code) dari ec/keywords.py agar selalu sinkron.

Pakai:  python tools/gen_grammar.py
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from ec.keywords import EN, ID  # noqa: E402

OUT = os.path.join(ROOT, "editors", "vscode", "syntaxes")
LOGIC = {"en": ["and", "or", "not", "in"], "id": ["dan", "atau", "bukan", "di"]}
CONTROL = {"if", "else", "repeat", "while", "each", "stop", "skip"}


def alt(words):
    return "|".join(sorted(set(words), key=lambda w: (-len(w), w)))


def build(lang):
    by = {}
    for word, canon in lang.stmt.items():
        by.setdefault(canon, []).append(word)
    control = [w for c in CONTROL for w in by.get(c, [])]
    if lang.code == "en":
        control.append("elif")
        elif_pattern = None
    else:
        elif_pattern = r"\batau\s+jika\b"
    other = [w for c in ("show", "ask", "use", "call", "give", "set", "fix")
             for w in by[c]]
    fc = by["fc"]
    consts = [k for k, v in lang.expr.items() if v in ("True", "False", "None")]
    notes = by["note"]

    patterns = [
        {"name": "comment.line.note.%s" % lang.code,
         "match": r"^\s*(?:%s)\b.*$" % alt(notes)},
        {"name": "comment.line.double-slash.%s" % lang.code, "match": r"//.*$"},
        {"name": "string.quoted.double.%s" % lang.code, "begin": '"', "end": '"|$',
         "patterns": [{"name": "constant.character.escape.%s" % lang.code,
                       "match": r"\\."}]},
        {"name": "string.quoted.single.%s" % lang.code, "begin": "'", "end": "'|$",
         "patterns": [{"name": "constant.character.escape.%s" % lang.code,
                       "match": r"\\."}]},
        {"match": r"\b(%s)\s+(\w+)" % alt(fc),
         "captures": {"1": {"name": "storage.type.function.%s" % lang.code},
                      "2": {"name": "entity.name.function.%s" % lang.code}}},
    ]
    if elif_pattern:
        patterns.append({"name": "keyword.control.%s" % lang.code,
                         "match": elif_pattern})
    patterns += [
        {"name": "keyword.control.%s" % lang.code,
         "match": r"\b(?:%s)\b" % alt(control)},
        {"name": "keyword.other.%s" % lang.code,
         "match": r"\b(?:%s)\b" % alt(other)},
        {"name": "keyword.operator.word.%s" % lang.code,
         "match": r"\b(?:%s)\b" % alt(LOGIC[lang.code])},
        {"name": "constant.language.%s" % lang.code,
         "match": r"\b(?:%s)\b" % alt(consts)},
        {"name": "constant.numeric.%s" % lang.code,
         "match": r"\b\d+(?:\.\d+)?\b"},
        {"name": "entity.name.function.call.%s" % lang.code,
         "match": r"\b[^\W\d]\w*(?=\s*\()"},
    ]
    return {
        "$schema": "https://raw.githubusercontent.com/martinring/tmlanguage/master/tmlanguage.json",
        "name": "Easy Code (%s)" % lang.ext,
        "scopeName": "source.%s" % lang.code if lang.code == "en" else "source.ecid",
        "patterns": patterns,
    }


def main():
    os.makedirs(OUT, exist_ok=True)
    for lang, fname in ((EN, "ec.tmLanguage.json"), (ID, "ecid.tmLanguage.json")):
        g = build(lang)
        if lang.code == "en":
            g["scopeName"] = "source.ec"
        with open(os.path.join(OUT, fname), "w", encoding="utf-8") as fh:
            json.dump(g, fh, indent=2, ensure_ascii=False)
            fh.write("\n")
        print("ditulis:", os.path.join("editors", "vscode", "syntaxes", fname))


if __name__ == "__main__":
    main()
