"""Build a portable source patch and audit publication artifacts."""
import getpass
from pathlib import Path
import re
import subprocess

root=Path(__file__).resolve().parent
def new_file(src,dest):
    lines=(root/src).read_text().splitlines()
    return [f'diff --git a/{dest} b/{dest}', 'new file mode 100644',
            '--- /dev/null', f'+++ b/{dest}',f'@@ -0,0 +1,{len(lines)} @@',
            *('+'+line for line in lines)]

patch=['diff --git a/papers/lean/Papers.lean b/papers/lean/Papers.lean',
       '--- a/papers/lean/Papers.lean','+++ b/papers/lean/Papers.lean',
       '@@ -83,3 +83,6 @@',
       ' import Papers.Holmstrom1979.ValueOfInformation',
       ' import Papers.Holmstrom1979.ValueOfInformationNecessity',
       ' import Papers.Holmstrom1979.ValueOfInformationSufficiency',
       *('+'+s for s in (root/'papers/lean/Papers.lean').read_text().splitlines())]
patch += ['diff --git a/papers/README.md b/papers/README.md',
          '--- a/papers/README.md','+++ b/papers/README.md','@@ -7,4 +7,5 @@',
          ' ',' | Folder | Paper |',' |---|---|',
          '+| `Shapley1953` | [How much does a stable split cost?](Shapley1953/main.tex) '
          'The Shapley value, balancedness and the joint cost of core repair. |',
          ' | `Holmstrom1979` | Bengt Holmström, "Moral Hazard and Observability," '
          '*The Bell Journal of Economics* 10(1), Spring 1979, pp. 74–91. <https://doi.org/10.2307/3003320> |']
for src in sorted((root/'papers/lean/Papers/Shapley1953').glob('*.lean')):
    rel=src.relative_to(root)
    patch+=new_file(rel,rel)
ledger='ledger/paper-reference/Shapley1953.md'
patch+=new_file(ledger,ledger)
for s in ('main.tex','vertices.tex','policy.tex','verify.py','verification.txt',
          'assumptions.tsv','Audit.lean'):
    patch+=new_file(s,'papers/Shapley1953/'+s)
(root/'upstream.patch').write_text('\n'.join(patch)+'\n')
scan=b'\n'.join(subprocess.check_output(cmd,cwd=root) for cmd in (
    ['pdftotext','main.pdf','-'],['pdfinfo','main.pdf'],
    ['qpdf','--qdf','--object-streams=disable','main.pdf','-']))
pattern=rb'/(?:home|mnt|Users)/|[a-z]:\\[a-z]+\\|\bD-0[0-9]{3}\b|d0[0-9]{3}-|_[0-9]{4}\b'
user=getpass.getuser().encode()
def check(data,label):
    if re.search(pattern,data,re.I) or (len(user)>=5 and user in data):
        raise SystemExit('Local identifier in '+str(label))
check(scan,'PDF export')
for child in root.iterdir():
    if child.name=='.lake':
        continue
    for f in ([child] if child.is_file() else child.rglob('*')):
        if f.is_file():
            check(f.read_bytes(),f.relative_to(root))
print('Local identifier checks passed for all package files and the expanded PDF.')
