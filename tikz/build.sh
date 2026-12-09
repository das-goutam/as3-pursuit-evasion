#!/usr/bin/env bash
# Compile the TikZ figures of the paper (Figs. 1, 3, 6 and 7) into figures/tikz/*.pdf and
# the README images docs/images/*.png. This needs pdflatex with TikZ and pgfplots, and
# pdftoppm (poppler). The .tex files in this folder are the sources used in the paper.
set -euo pipefail
cd "$(dirname "$0")"
SRC=$(pwd)
OUT=../figures/tikz
IMG=../docs/images
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
mkdir -p "$OUT" "$IMG"

PREAMBLE='\documentclass[border=4pt]{standalone}
\usepackage{times}
\usepackage{amsmath,amssymb}
\usepackage{tikz}
\usepackage{pgfplots}
\pgfplotsset{compat=1.18}
\usetikzlibrary{shapes.geometric,arrows.meta,calc}
\usepgfplotslibrary{fillbetween}
\newcommand{\mc}[1]{\mathcal{#1}}'

build() {   # $1 output name, $2 document body
    printf '%s\n\\begin{document}\n%s\n\\end{document}\n' "$PREAMBLE" "$2" > "$TMP/doc_$1.tex"
    (cd "$TMP" && TEXINPUTS="$SRC:" pdflatex -interaction=nonstopmode -halt-on-error "doc_$1.tex" > "$1.out" \
        || { tail -n 30 "$1.out"; exit 1; })
    cp "$TMP/doc_$1.pdf" "$OUT/$1.pdf"
    pdftoppm -r 200 -png -singlefile "$OUT/$1.pdf" "$IMG/$1"
    echo "wrote $OUT/$1.pdf"
}

build illustration '\input{illustration}'
build as3_types '\begin{tabular}{ccc}
\input{transition} & \input{repulsive} & \input{attractive} \\
(a) Transition type & (b) Divergence type & (c) Attraction type
\end{tabular}'
build phase1 '\input{phase1}'
build phase2 '\input{phase2}'
