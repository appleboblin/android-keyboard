#!/usr/bin/env bash
# Build the Bopomofo dictionary package (.dict) that FUTO Keyboard imports.
#
# Run from the repository root, inside the dev shell:
#   nix develop -c bash bopomofo/dictionary/build.sh
#
# Output: build/bopomofo/zidian-bopomofo-mcb-20261209.dict
# The package starts from FUTO's stock Chinese dictionary (source/zidian.dict)
# and adds the Bopomofo schemas and a Zhuyin table dictionary generated from
# source/zhuyin_cedict.tsv. See BOPOMOFO.md.
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
SRC="$HERE/source"
NAME="zidian-bopomofo-mcb-test"   # the name the app shows; kept so it replaces earlier test builds
VERSION="20261209"                # integer; the app parses it with toInt()
WORK="$ROOT/build/bopomofo/work"
OUT="$ROOT/build/bopomofo/zidian-bopomofo-mcb-$VERSION.dict"

for tool in python3 unzip zip; do
  command -v "$tool" >/dev/null || {
    echo "missing $tool: run this inside 'nix develop'" >&2
    exit 1
  }
done

rm -rf "$WORK"
mkdir -p "$WORK"

echo "== extracting the stock dictionary"
unzip -q "$SRC/zidian.dict" -d "$WORK"

echo "== adding the Bopomofo schemas"
cp "$SRC/bopomofo.schema.yaml" "$SRC/bopomofo_tw.schema.yaml" "$WORK/"

echo "== generating zhuyin_mcb.dict.yaml"
ZHUYIN_WORK="$WORK" python3 "$HERE/build_mcb_rime.py"

echo "== pointing the schemas at the Zhuyin table"
ZHUYIN_WORK="$WORK" python3 "$HERE/rewrite_schema.py"

echo "== adding licences and package metadata"
cp "$SRC/ZH_CEDICT_LICENSE.txt" "$SRC/DYNAMIC_ZHUYIN_LICENSE.txt" "$SRC/NOTICE_zhuyin_mcb.txt" "$WORK/"
printf '%s' "$NAME" > "$WORK/FUTOKeyboard_ChineseDictionary_Name"
printf '%s' "$VERSION" > "$WORK/FUTOKeyboard_ChineseDictionary_Version"

echo "== zipping"
rm -f "$OUT"
(cd "$WORK" && zip -q -r -X -9 "$OUT" .)

ls -l "$OUT"
