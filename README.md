# Choosing a prefix of reversed columns for a toroidal tour

**Tatsuhiko Takimoto** (independent researcher)

Version 1.0.0 — 2026-11-30. DOI: —.

Reverse the first s columns of the torus, keep the other columns down and every row right. When does the walk visit every occupied cell before returning? The [paper](packet/paper.pdf) ([LaTeX source](packet/paper.tex)) gives an exact cycle count for gcd(n,k−1) ≤ s < n from at most five integer widths and uses it to choose a length from the board parameters.

For odd n > k ≥ 3, set h = k − 1, r = n mod h and g = gcd(h,r). Counting one pair (h,r) with g ≥ 3 per base, **2,368,347 bases through k = 10001** each have a prefix witness. At the larger cutoff, 27 bases fall outside the specified baseline; a two-center rule covers 15 and a divisor rule covers 12. Each of those 27 representatives was also walked one cell at a time.

Not claimed: existence of a single reversed prefix for every odd k, an obstruction at every depth on one board, Conjecture 2.3 of Mella and Pasotti, priority, a machine-checked formal proof of the general theorems, and human peer review. See [`packet/NOT-CLAIMED.md`](packet/NOT-CLAIMED.md).

## Contents

- [`packet/`](packet/): the distributed packet, unchanged: paper, code, saved evidence, [claims](packet/claims.json) ([claim table](packet/CLAIMS.md)), [verification record](packet/VERIFICATION.md), [references](packet/REFERENCES.md), and a [Japanese README](packet/README.ja.md).

## Reproduce

The commands are in [`packet/VERIFY.md`](packet/VERIFY.md). From the `packet/` directory, in a Linux shell with bash, g++ (C++17), Python 3 (standard library) and pdfTeX:

```bash
python3 -B code/manifest.py
work=$(mktemp -d ../tour-replay.XXXXXXXX)
bash code/replay.sh "$work"
python3 -B code/manifest.py
```

The first and last commands check every packet file against `packet/MANIFEST.json`. The replay regenerates the tables, rebuilds the paper and compares each result with the saved evidence. The reference build and the PDF reproducibility conditions are in `packet/VERIFY.md` and `packet/tex-environment.txt`. The workflow in [`.github/workflows/verify.yml`](.github/workflows/verify.yml) runs these commands.

## Authorship and AI assistance

Tatsuhiko Takimoto is the author and bears responsibility for the claims. OpenAI Codex assisted with mathematical derivations, implementation, calculations, literature comparison and manuscript preparation. Google Gemini suggested candidate displacement rules. Anthropic Claude evaluated the scope of the results. The return criterion of Costa, Dalai and Pasotti and the width reduction of Karnauhova and Liebscher are the starting points of the construction.

## License

Code and CI: Apache-2.0. Article, original text and data: CC BY 4.0. See [LICENSE](LICENSE) and the full license texts [Apache-2.0.txt](Apache-2.0.txt), [CC-BY-4.0.txt](CC-BY-4.0.txt). Cited third-party publications are not redistributed.
