# Reproducing the paper and census

Copy the packet into an empty directory on Linux. Start Bash in the packet root. The working directory created by the second command is a fresh sibling. Outputs, executables and TeX auxiliary files go there. All inputs are in the packet. Run the following four commands in the same shell, in order.

```bash
python3 -B code/manifest.py
work=$(mktemp -d ../tour-replay.XXXXXXXX)
bash code/replay.sh "$work"
python3 -B code/manifest.py
```

The reference build uses Debian GNU/Linux 13.6 (amd64), bash, GNU coreutils, awk, GCC/G++ 14.2.0 (C++17), CPython 3.12.14 (standard library) and pdfTeX 1.40.26 (TeX Live 2025/dev/Debian). Packages include article, fontenc, Latin Modern, amsmath, amssymb, booktabs, geometry and hyperref. The build uses LC_ALL=C, TZ=UTC, SOURCE_DATE_EPOCH=1795737600 and FORCE_SOURCE_DATE=1. Font files, the TeX format and package versions affect binary reproduction. Consult [the TeX environment](tex-environment.txt) to match the reference. The source omits variable PDF dates, trailer ID and engine path information. Two passes use the fixed job name paper, in the work directory with shell escape disabled.

The script regenerates numbers.tex from the saved tables, checks it byte for byte, builds paper.pdf, calls cmp and prints both SHA-256 values. It audits the short-width records (including the expanded TSV) and summarizes the all-length counts. Those two operations read the archived outputs. Their original generators are provided in code/short and code/widths. It then rebuilds the complete coverage.csv for the smaller cutoff, the diagnostic examples, finite.txt and outside.csv for the larger cutoff and tour.txt by a literal walk on the 27 representatives. Each residual orbit must first return at exactly n₀k physical steps.

The program code/sieve/witness.py accepts h and r, in that order. For example the replay calls it with 2324 21 and with 2884 455. It emits k, n₀, h, r, the baseline decision, the successful rule, s and its five-width cycle count. Its census mode recovers and checks the actual length for every base. The 2,368,347 data rows have SHA-256 `83dd613456b3c9c44016187fdfd3baebc05ac7dbb9456a9152202e62a72188be`. Hash the ASCII bytes after the first LF through the final LF, in increasing (h,r) order. Fields use comma delimiters and minimal double quoting, with embedded double quotes doubled. The first line is `k,n0,h,r,baseline,first_rule,s,cycles`. Adding --csv to --census streams the full table. The replay separates its diagnostic stream, decodes the eight CSV columns and checks the raw data bytes independently with pipefail enabled. The distribution keeps the digest and the compact rule tables. The final comparison compiles the board walker and the minimality enumeration for Section 8, checks the two families and compares their output with evidence/prime/verification.txt. The other commands replay the small sieve, CRT window, endpoint, band and rotation computations and compare their saved outputs byte for byte.

MANIFEST.json lists every distributed file, including hidden files, with its relative path, SHA-256 and byte count. It omits itself because its own digest would depend on the field containing it. The checker reports missing paths, extra paths and size or hash mismatches, and exits nonzero on differences.
