#!/usr/bin/env bash
# Run with bash from the packet root. Generated files go to the empty work area.
set -euo pipefail
src=$PWD
work=$(realpath "$1")
cd "$work"
export LC_ALL=C TZ=UTC SOURCE_DATE_EPOCH=1795737600 FORCE_SOURCE_DATE=1
cxx() { g++ -O3 -std=c++17 "$src/code/$1" -o "$2"; }
same() {
    cmp "$1" "$src/evidence/$2"
    printf 'evidence/%s cmp rc=0\n' "$2"
}

python3 -B "$src/code/numbers.py" > numbers.tex
cmp numbers.tex "$src/numbers.tex"
cp "$src/paper.tex" .
pdflatex -no-shell-escape -halt-on-error -interaction=batchmode paper.tex
pdflatex -no-shell-escape -halt-on-error -interaction=batchmode paper.tex
cmp paper.pdf "$src/paper.pdf"
sha256sum "$src/paper.pdf" paper.pdf

python3 -B "$src/code/short/audit.py"
python3 -B "$src/code/short/check_reduction.py"
python3 -B "$src/code/widths/summarize.py" < "$src/evidence/widths/counts.csv"
cxx cover/verify.cpp cover
./cover cover > coverage.csv
same coverage.csv cover/coverage.csv
./cover diagnostic > diagnostic.txt
same diagnostic.txt cover/diagnostic.txt
./cover small > small.csv
same small.csv cover/small.csv
python3 -B "$src/code/cover/audit.py" "$work"

python3 -B "$src/code/sieve/finite.py" > finite.txt
same finite.txt sieve/finite.txt
same outside.csv sieve/outside.csv
awk -F, 'NR>1 {print $1,$2,$7}' outside.csv > tours.in
cxx sieve/tour.cpp tour
./tour < tours.in > tour.txt
same tour.txt sieve/tour.txt
python3 -B "$src/code/sieve/witness.py" 2324 21
python3 -B "$src/code/sieve/witness.py" 2884 455
python3 -B "$src/code/sieve/witness.py" --census --csv 2> internal.txt |
    python3 -B "$src/code/sieve/check_csv.py" > prefixes.txt
cmp internal.txt prefixes.txt
same prefixes.txt sieve/prefixes.txt
cxx sieve/physical.cpp physical
python3 -B "$src/code/sieve/small.py" ./physical > small.txt
same small.txt sieve/small.txt
python3 -B "$src/code/sieve/obstruction.py" > obstruction.txt
same obstruction.txt sieve/obstruction.txt
same obstruction.csv sieve/obstruction.csv
python3 -B "$src/code/sieve/boundaries.py" > boundaries.txt
same boundaries.txt sieve/boundaries.txt

python3 -B "$src/code/bands/verify.py" > counts.json
same counts.json bands/counts.json
cxx rotation/verify.cpp rotation
./rotation > results.txt
same results.txt rotation/results.txt

cxx prime/board.cpp board
cxx prime/prefix.cpp prefix
python3 -B "$src/code/prime/verify.py" > prime.txt
same prime.txt prime/verification.txt
