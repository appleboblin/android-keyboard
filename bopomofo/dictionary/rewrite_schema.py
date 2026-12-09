#!/usr/bin/env python3
"""Rewrite the Bopomofo Rime schemas to use the generated table dictionary.

The input bopomofo.schema.yaml is the stock rime-bopomofo schema that build.sh
copies from source/ into ZHUYIN_WORK. The script overwrites it and
bopomofo_tw.schema.yaml in place.

It also removes `reverse_lookup.comment_format`. That block starts with a
`zhuyin:/pinyin_to_zhuyin` patch from a zhuyin.yaml the package doesn't ship,
and Rime can't build the schema without it. The block's other lines only make
sense after that patch, so the whole block goes.
"""
import os
from pathlib import Path

WORK = Path(os.environ["ZHUYIN_WORK"])

SOURCE = "1qaz2wsxedcrfv5tgbyhnujm8ik,9ol.0p;/-@ 6347"
TARGET = "ㄅㄆㄇㄈㄉㄊㄋㄌㄍㄎㄏㄐㄑㄒㄓㄔㄕㄖㄗㄘㄙㄧㄨㄩㄚㄛㄜㄝㄞㄟㄠㄡㄢㄣㄤㄥㄦˉˉˊˇˋ˙"

SPELLER = """speller:
  alphabet: '1qaz2wsxedcrfv5tgbyhnujm8ik,9ol.0p;/-@ 6347'
  delimiter: "'"
  use_space: true
  # The layout sends a space for the first tone; the table dictionary uses @.
  algebra:
    - xform/ /@/
"""

TRANSLATOR = f"""translator:
  dictionary: zhuyin_mcb
  prism: bopomofo
  enable_sentence: true
  enable_completion: true
  enable_user_dict: true
  initial_quality: 1
  preedit_format:
    - "xlit|{SOURCE}|{TARGET}|"
"""


def main() -> None:
    path = WORK / "bopomofo.schema.yaml"
    text = path.read_text(encoding="utf-8")

    # Use the table translator instead of the script translator.
    text = text.replace("    - script_translator\n", "    - table_translator\n")

    # Replace the speller block.
    start = text.index("speller:\n")
    end = text.index("translator:\n", start)
    text = text[:start] + SPELLER + "\n" + text[end:]

    # Replace the main translator block (stop at custom_phrase).
    start = text.index("translator:\n")
    end = text.index("custom_phrase:\n", start)
    text = text[:start] + TRANSLATOR + "\n" + text[end:]

    # Drop reverse_lookup.comment_format. Without the zhuyin:/pinyin_to_zhuyin
    # patch its lines turn stroke comments into nonsense (e.g. 一 -> "ㄨ ㄨ@").
    start = text.index("  comment_format:\n")
    end = text.index("\npunctuator:\n", start)
    text = text[:start] + text[end + 1:]

    path.write_text(text, encoding="utf-8")

    tw = WORK / "bopomofo_tw.schema.yaml"
    tw.write_text(
        """__include: bopomofo.schema:/

# 默認的opencc字形轉換選項設爲臺灣字形標準
__patch:
  - switches/@2/reset: 3
  - bopomofo_tw.custom:/patch?

schema:
  schema_id: bopomofo_tw
  name: 注音·臺灣正體
  version: '3.1'
  author:
    - 佛振 <chen.sst@gmail.com>
  description: |
    注音符號輸入，採用「大千式」鍵盤排列，輸出臺灣正體字形。
""",
        encoding="utf-8",
    )

    print("rewrote", path)
    print("rewrote", tw)


if __name__ == "__main__":
    main()
