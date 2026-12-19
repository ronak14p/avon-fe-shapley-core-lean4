#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export PATH="$HOME/.elan/toolchains/leanprover--lean4---v4.33.1/bin:$HOME/.local/bin:$PATH"
export SOURCE_DATE_EPOCH=1767225600 LEAN_NUM_THREADS=4 PYTHONDONTWRITEBYTECODE=1
mkdir -p .lake
lean --version | grep 'version 4.33.1'
lake build | tee .lake/library.log
if grep -Eq 'warning:|error:' .lake/library.log; then exit 1; fi
python3 audit.py
python3 verify.py | tee verification.txt
tectonic -C -Z deterministic-mode --keep-logs main.tex >.lake/typeset.log 2>&1 || {
    tail -30 .lake/typeset.log; exit 1
}
mv main.log .lake/manuscript.log
if grep -E 'Overfull|Underfull|Warning|Missing character' .lake/manuscript.log; then exit 1; fi
qpdf --check main.pdf
pdfinfo main.pdf | grep -E '^Pages: +13$'
python3 package.py
sha256sum --check SHA256SUMS.txt
diff -u <(cut -c67- SHA256SUMS.txt) \
    <(find . -path ./.lake -prune -o -type f ! -name SHA256SUMS.txt -printf '%P\n' | LC_ALL=C sort)
