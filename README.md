# How much does a stable split cost?

[Read the paper](main.pdf) · [Assumption ledger](ledger/paper-reference/Shapley1953.md) · [Exact Lean types](assumptions.tsv) · [Theorem dependencies](axioms.txt) · [Rational checks](verification.txt)

## Results

The paper compares an extra payment per participant with a fixed charge on each departing coalition. Given the minimum separate costs, Theorems 6 and 7 identify which joint policies can work, which are guaranteed to work and every possible sup-norm distance to a balanced game under anonymity. A capped worth profile constructs witnesses. Theorem 8 bounds the first excess under individual rationality by a sharp factor of n − 1.

The library verifies both fixed-population Shapley and Young characterizations on normalized real games, the unanimity expansion, the convex-game vertex theorem and the full Bondareva–Shapley equivalence. For convex games the barycenter uses permutation multiplicities. The value lies in the relative interior. A coalition receives a strict surplus precisely when its worth plus its complement's worth is less than the grand worth. Figure 1 gives a counterexample to averaging distinct vertices uniformly.

The distances measure perturbations of the game. A departure charge relaxes each proper constraint including singleton constraints. The protected nucleolus uses individual rationality and lexicographic minimization of proper excesses. The proofs bound its first excess for any optimizer and establish existence for the sharp example. General existence, uniqueness and computation of later nucleolus levels are outside the scope.

## Reproduce

Use Lean and Mathlib v4.33.1 at the locked revisions, Python 3.10 or later, Bash, GNU coreutils, Tectonic 0.17.0 with its bundle cached, Poppler and qpdf. On a fresh copy install the pinned Lean toolchain and run `lake exe cache get` to populate dependencies. Run Tectonic once with network access if the TeX bundle is missing.

Run `./build.sh` in the package directory. It checks the Lean version, builds the library, regenerates the theorem audit and assumption records, runs the rational checks, typesets the PDF at a fixed epoch, checks the layout and identifiers, regenerates the patch and verifies all hashes and file names. Byte identity is scoped to the same toolchain and cached bundle. The manifest covers all files except itself and the local Lake cache.

Run `python3 verify.py` separately for the standard-library rational enumerator. It writes the two TikZ sources and prints the receipt. All numerical assertions use exact arithmetic. The script enumerates three-player basic balanced collections and primal active sets independently, checks vertex sets, compares order averages with unanimity dividends and exercises the endpoint and singleton constructions. Python and typesetting are outside the Lean trust boundary.

## Source map

All eight modules are under [the paper namespace](papers/lean/Papers/Shapley1953/).

| Module | Contents |
| --- | --- |
| Value | Orders, increments, symmetry, efficiency and monotonicity |
| Characterization | Unanimity expansion, marginality induction and both equivalences |
| Convex | Prefix inequalities, vertex equivalence, multiplicities and strict cut test |
| Elimination | Finite Fourier–Motzkin elimination with a row invariant |
| Balance | Certificate invariant and both directions of balancedness |
| Repair | Exact directional prices, distances and general inequalities |
| Frontier | Anonymous policy tests and all attainable distances |
| Nucleolus | Lexicographic comparison, protected payoffs and the sharp example |

[Audit.lean](Audit.lean) queries every theorem with `#print axioms` and every declaration with `#check`. The generated TSV contains one row per binder and conclusion or codomain. Classifications compare with the accompanying paper, using its explicit modern versions of the historical results. They carry no independent upstream review status.

## Compatibility

The [local source patch](upstream.patch) targets [Formal Economics](https://github.com/formal-economics/formal-economics/tree/0747db1a64949b3b1d744fa76eb46898fca7d518). Apply it from a clean checkout of that revision using `git apply`. It extends the existing library root, adds a paper index entry, the eight modules, the assumption ledger and reproducible manuscript sources. It leaves the generated upstream status snapshot unchanged. The standalone root file in this package contains only the three new imports.

[Compatibility evidence](compatibility.txt) records a separate build under the repository's Lean and Mathlib v4.31.0 pins. All eight modules built without warnings and the integrated `lake build Papers` completed. The existing library reported unrelated warnings including six unfinished declarations. All 89 contributed theorems were audited in that environment as well. The source patch passed a whitespace-strict application check. No upstream submission or acceptance is implied.

## Scope and prior work

The local search covered 84 catalog entries and 30 other research directories, including concurrent projects. Related work exists. A federated-compute study already treats marginal inclusion, balanced-weight necessity and special least-core and nucleolus formulas. Cost-recovery hierarchies, voting power and matching also share terminology. The scan found no duplicate of the paired policy tests, distance interval or sharp protected-payoff construction. It cannot establish worldwide priority.

The manuscript cites [earlier subsidy bounds](https://ijcai.org/proceedings/2011/0060.pdf), [weighted Euclidean projection](https://arxiv.org/abs/2601.15318) and [a prior Lean balancedness development](https://www.cslib.io/cslib-frontier/CslibFrontier/GameTheory/Cooperative/Core.html). The new proof uses finite elimination and does not depend on that library.
