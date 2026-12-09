#!/usr/bin/env python3
"""Convert Dynamic Zhuyin's zhuyin_cedict.tsv into a Rime table dictionary.

Reads source/zhuyin_cedict.tsv next to this script and writes
zhuyin_mcb.dict.yaml into the directory named by ZHUYIN_WORK. build.sh runs
it. The output is deterministic.
"""
import os
from pathlib import Path

SRC = Path(__file__).resolve().parent / "source" / "zhuyin_cedict.tsv"
OUT = Path(os.environ["ZHUYIN_WORK"]) / "zhuyin_mcb.dict.yaml"

KEY = {
    "ㄅ": "1", "ㄆ": "q", "ㄇ": "a", "ㄈ": "z",
    "ㄉ": "2", "ㄊ": "w", "ㄋ": "s", "ㄌ": "x",
    "ㄍ": "e", "ㄎ": "d", "ㄏ": "c",
    "ㄐ": "r", "ㄑ": "f", "ㄒ": "v",
    "ㄓ": "5", "ㄔ": "t", "ㄕ": "g", "ㄖ": "b",
    "ㄗ": "y", "ㄘ": "h", "ㄙ": "n",
    "ㄧ": "u", "ㄨ": "j", "ㄩ": "m",
    "ㄚ": "8", "ㄛ": "i", "ㄜ": "k", "ㄝ": ",",
    "ㄞ": "9", "ㄟ": "o", "ㄠ": "l", "ㄡ": ".",
    "ㄢ": "0", "ㄣ": "p", "ㄤ": ";", "ㄥ": "/", "ㄦ": "-",
    "ˉ": "@", "ˊ": "6", "ˇ": "3", "ˋ": "4", "˙": "7",
}

MAX_CANDIDATES = 64
BASE_WEIGHT = 1_000_000


def convert_key(zhuyin: str) -> str | None:
    out = []
    for ch in zhuyin:
        key = KEY.get(ch)
        if key is None:
            return None
        out.append(key)
    return "".join(out)


def main() -> None:
    # code -> (text -> best weight)
    codes: dict[str, dict[str, int]] = {}
    unknown = 0
    lines = 0
    for raw in SRC.read_text(encoding="utf-8").splitlines():
        if not raw or raw.startswith("#") or "\t" not in raw:
            continue
        zhuyin, candidates = raw.split("\t", 1)
        code = convert_key(zhuyin)
        if code is None:
            unknown += 1
            continue
        texts = candidates.split()
        bucket = codes.setdefault(code, {})
        for rank, text in enumerate(texts[:MAX_CANDIDATES]):
            if not text:
                continue
            weight = BASE_WEIGHT - rank
            if weight > bucket.get(text, -1):
                bucket[text] = weight
        lines += 1

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="\n") as f:
        f.write("# Rime table dictionary generated from Dynamic Zhuyin Keyboard data\n")
        f.write("# Source: CC-CEDICT (CC BY-SA 4.0) + McBopomofo (MIT)\n")
        f.write("# https://github.com/RaibowSky/dynamic-zhuyin-keyboard\n")
        f.write("---\n")
        f.write("name: zhuyin_mcb\n")
        f.write('version: "2026.12.07"\n')
        f.write("sort: by_weight\n")
        f.write("use_preset_vocabulary: false\n")
        f.write("columns:\n")
        f.write("  - text\n")
        f.write("  - code\n")
        f.write("  - weight\n")
        f.write("...\n")
        entries = 0
        for code in sorted(codes):
            bucket = codes[code]
            for text, weight in sorted(bucket.items(), key=lambda kv: (-kv[1], kv[0])):
                f.write(f"{text}\t{code}\t{weight}\n")
                entries += 1

    print(f"source lines={lines} unknown={unknown} codes={len(codes)} entries={entries}")
    print(f"output={OUT} size={OUT.stat().st_size}")


if __name__ == "__main__":
    main()
