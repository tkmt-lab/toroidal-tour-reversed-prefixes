# Choosing a prefix of reversed columns for a toroidal tour

Tatsuhiko Takimoto · manuscript and computational evidence · version 1.0.0

Reverse the first s columns, keep the other columns down and every row right. When does the walk visit every occupied cell before returning? The [paper](paper.pdf) gives an exact cycle count for gcd(n,k−1) ≤ s < n from at most five integer widths and uses it to choose a length from the board parameters. [LaTeX source](paper.tex) · [日本語](README.ja.md)

For odd n > k ≥ 3, set h = k − 1, r = n mod h (the least nonnegative residue), and g = gcd(h,r). Counting one pair (h,r) with g ≥ 3 per base gives **2,368,347 bases through k = 10001**. Every one has a prefix witness. The least board has side n₀ = h+r. The return permutation for that prefix also applies to every extension n₀+λh. Through k = 1999 there are **94,577** bases. At the larger cutoff, **27** fall outside the specified baseline. The two-center rule covers 15, and the divisor rule covers 12 (10 positive, 2 negative). Each of those 27 representatives was also walked one cell at a time.

For g≥3 and 3≤u<d/2 the baseline tries both signs with 0<|e|<g and |e| dividing Δ=r−|A−B|. Here d=h/g, u=r/g, m=ceil(h/(2r)), A=(m−1)r and B=h−mr. The separate positive center length e=v/2 uses the hypotheses of PAIR in §5. This same baseline defines the minimum in §8.

## Read a result or reproduce a witness

- Sections 1–3 move from the board to the five widths and the three-width gcd. Sections 4–5 give the band, divisor, two-length and signed rotation tests. The [claim table](CLAIMS.md) links every statement to its conditions, derivation and verification record.
- Section 6 gives rule order and denominators. For example, on (k,n₀) = (2325,2345) the four default lengths give 3, 5, 11 and 3 cycles. Switch M returns 1170 with one cycle. At (2885,3339) the baseline is exhausted and the divisor rule returns 1669. The [27-row table](evidence/sieve/outside.csv) records both checks at each residual length.
- Section 7 constructs a board for each prescribed finite depth. The two-length guarantee requires at least one of its two gcds to equal one. The width-one divisor test requires one sign working for every target prime. Section 5 uses adjacent visit order for its prime-width bound. Existence for arbitrary k, an obstruction at every depth on one board, and Conjecture 2.3 are outside the claims. [Scope](NOT-CLAIMED.md)
- Section 8 gives the constant-step count and its bound per sign and absolute step (P1), and the one-or-three-cycle test for two transpositions (P2). Both adjacent-order families can miss every tour they test (P3). The sequence with r=231 still tours at s=9, and the least baseline residual with this property, (30145,30267), tours at s=5. [Verification](VERIFICATION.md#limits-and-partial-theorems)
- Use the [reproduction guide](VERIFY.md) to regenerate the census, recover the chosen prefix for a given base, compare the saved tables and rebuild the PDF. The [verification record](VERIFICATION.md) identifies the proof reading and the separate finite implementations. [Bibliographic sources](REFERENCES.md)

## Authorship and AI assistance

Tatsuhiko Takimoto is the author and bears responsibility for the claims. OpenAI Codex assisted with mathematical derivations, implementation, calculations, literature comparison and manuscript preparation. Google Gemini suggested candidate displacement rules. Anthropic Claude evaluated the scope of the results. The return criterion of Costa, Dalai and Pasotti and the width reduction of Karnauhova and Liebscher are the starting points of the construction.
