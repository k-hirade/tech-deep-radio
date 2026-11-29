#!/usr/bin/env python3
"""台本の字数を数え、読みが未登録の英字の語を挙げる。
使い方: python3 scripts/count_chars.py episodes/<ID>
字数は話者記号 `T|` `Y|` を除いた本文の文字数。英字の語は config/readings.json に読みがないと、音声合成で正しく読まれない。
"""
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORD = re.compile(r"[A-Za-z][A-Za-z0-9]*(?:[.+#'-][A-Za-z0-9]+)*[+#]*")


def lines(ep_dir):
    for path in sorted(glob.glob(os.path.join(ep_dir, "script_*.txt"))):
        with open(path, encoding="utf-8") as f:
            for s in f:
                s = s.strip()
                if s:
                    yield os.path.basename(path), s


def count(ep_dir):
    per_file = {}
    for name, s in lines(ep_dir):
        per_file[name] = per_file.get(name, 0) + len(s) - 2
    return per_file


def missing_readings(ep_dir):
    """読みが未登録の英字の語（synthesize.py の置き換えを済ませたあとに英字が残るもの）。"""
    with open(os.path.join(ROOT, "config", "readings.json"), encoding="utf-8") as f:
        readings = json.load(f)
    words = sorted(readings, key=len, reverse=True)
    found = {}
    for _, s in lines(ep_dir):
        text = s[2:]
        for w in words:
            text = re.sub(rf"(?<![A-Za-z]){re.escape(w)}(?![A-Za-z])", "", text)
        for m in WORD.findall(text):
            found[m] = found.get(m, 0) + 1
    return found


if __name__ == "__main__":
    files = count(sys.argv[1])
    for name, n in files.items():
        print(f"{name}\t{n}")
    print(f"合計\t{sum(files.values())}")
    missing = missing_readings(sys.argv[1])
    if missing:
        print("読みが未登録の英字（config/readings.json に追記すること）: "
              + ", ".join(f"{w}({n})" for w, n in sorted(missing.items())))
    else:
        print("読みが未登録の英字: なし")
