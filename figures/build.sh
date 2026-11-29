#!/usr/bin/env bash
# Compile figure .tex files -> PDF (vector) + PNG (200 dpi, for GitBook) + SVG.
# usage: ./build.sh [name ...]   (no args = all .tex in tex/ except the style file)
set -u
cd "$(dirname "$0")/tex"
names=("$@")
if [ ${#names[@]} -eq 0 ]; then
  names=($(ls *.tex | grep -v '^yuxi-style.tex$' | grep -v '^_' | sed 's/\.tex$//'))
fi
# icons first (other figures include them)
sorted=($(printf '%s\n' "${names[@]}" | grep '^icon_'; printf '%s\n' "${names[@]}" | grep -v '^icon_'))
for n in "${sorted[@]}"; do
  if timeout 600 xelatex -interaction=batchmode -halt-on-error "$n.tex" >/dev/null 2>&1; then
    cp "$n.pdf" ../out/pdf/
    pdftoppm -r 200 -png -singlefile "$n.pdf" "../out/png/$n"
    pdftocairo -svg "$n.pdf" "../out/svg/$n.svg" 2>/dev/null
    echo "OK   $n"
  else
    echo "FAIL $n  (see tex/$n.log)"; grep -m3 '^!' "$n.log"
  fi
done
rm -f *.aux *.log
