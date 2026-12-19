"""Rebuild the declaration ledger directly from Lean's elaborated signatures."""
import csv
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parent
NS = 'Papers.Shapley1953.'
SRC = ROOT/'papers/lean/Papers/Shapley1953'
sections = dict(Value='2', Characterization='3', Convex='4–5', Elimination='6',
                Balance='6', Repair='7–8', Frontier='9–10', Nucleolus='11')
items = {}
for source in sorted(SRC.glob('*.lean')):
    body = source.read_text()
    if re.search(r'\b(sorry|admit|axiom|unsafe|native_decide|opaque|implemented_by)\b',body):
        raise SystemExit(f'unapproved token in {source.name}')
    for line_no,line in enumerate(body.splitlines(),1):
        m = re.match(r'^(?:@\[simp\] )?(theorem|def|abbrev) (\w+)',line)
        if m:
            name = NS+m[2]
            if name in items:
                raise SystemExit('duplicate declaration')
            items[name] = (m[1],source.stem,line_no)
theorems = [n for n in items if items[n][0]=='theorem']
audit = ROOT/'Audit.lean'
audit.write_text('import Papers\n\n' + ''.join(f'#print axioms {n}\n' for n in theorems)
                 + '\n' + ''.join(f'#check {n}\n' for n in items))
raw = subprocess.check_output(['lake','env','lean',audit.name],cwd=ROOT,text=True)
lines = raw.splitlines()
receipts = {}
deps = set()
for name,line in zip(theorems,lines,strict=False):
    m = re.fullmatch(r"'([^']+)' (?:depends on axioms: \[(.*)\]|does not depend on any axioms)",line)
    if not m or m[1]!=name:
        raise SystemExit(line)
    if m[2]:
        deps.update(m[2].split(', '))
    receipts[name] = line
if len(items)!=142 or len(theorems)!=89 or len(receipts)!=len(theorems) or deps-{'propext','Classical.choice','Quot.sound'}:
    raise SystemExit('Incomplete or unexpected dependencies')
types = {}
for line in lines[len(theorems):]:
    if line.startswith(NS):
        name = line.split()[0]
        types[name] = line
    elif line.startswith(' '):
        types[name] += ' '+line.strip()
    else:
        raise SystemExit(line)
if list(types)!=list(items):
    raise SystemExit('Signature inventory mismatch')
(ROOT/'axioms.txt').write_text('\n'.join(receipts.values())+'\n')

def split_type(name, sig):
    rest = sig.removeprefix(name).replace(NS,'').strip()
    args=[]
    while rest and rest[0] in '([{':
        depth=0
        for j,ch in enumerate(rest):
            depth += int(ch in '([{')-int(ch in ')]}')
            if not depth:
                args.append(rest[:j+1])
                rest=rest[j+1:].strip()
                break
        else:
            raise ValueError(rest)
    if not rest.startswith(': '):
        raise ValueError(rest)
    return args,rest[2:]

def explain(arg):
    if arg=='[LinearOrder I]':
        return ('Player labels','LEAN-ONLY','Provides ranks and decidable membership. All permutations are included.')
    if arg in ('[Fintype I]', '[Finite I]'):
        return ('Finite player set','FAITHFUL','Finite sums, permutations or coalition families.')
    if arg=='[Nonempty I]':
        return ('At least one player','FAITHFUL','Required for the budget or a positive population. Redundant when a larger size is assumed.')
    if 'Endpoints ' in arg:
        return ('Admissible prices','FAITHFUL','0 ≤ c ≤ e ≤ (n−1)c in per capita subsidy units.')
    if 'Normal ' in arg: return ('Zero empty worth','FAITHFUL','The game is normalized at the empty coalition.')
    if 'Super ' in arg: return ('Convexity','FAITHFUL','Supermodularity on every pair of coalitions.')
    if 'Nucleolus ' in arg: return ('Lexicographic optimality','FAITHFUL','The Boolean proposition selects protection of singleton payoffs.')
    if 'Anonymous ' in arg: return ('Anonymity','FAITHFUL','Worth depends only on cardinality.')
    if 'Direction ' in arg: return ('Repair units','FAITHFUL','Nonnegative instruments with sum of coefficients at least one.')
    if 'Balanced ' in arg: return ('Balanced collection','FAITHFUL','Nonnegative weights cover each player once.')
    if arg=='[LinearOrder B]': return ('Order of scores','FAITHFUL','Comparison of the ranking keys in the sorting lemma.')
    if re.match(r'[({]h\w*\s*:',arg):
        return ('Explicit premise','FAITHFUL',arg[1:-1].split(':',1)[1].strip())
    return ('Quantified object','FAITHFUL','Parameter of the displayed model or proof step.')

ledger=['# Coalition values and repair costs','',
        'These classifications compare the Lean statements with the accompanying manuscript. '
        'Historical results use the modern formulations specified there. They have no upstream review status. '
        'The source module and line, full signature, and kernel dependencies appear in the companion TSV.','']
with (ROOT/'assumptions.tsv').open('w',newline='') as stream:
    out=csv.writer(stream,delimiter='\t',lineterminator='\n')
    out.writerow(['declaration','kind','module','line','section','binder','role','classification','reason',
                  'Lean signature','axiom receipt'])
    for name,(kind,module,line) in items.items():
        args,result=split_type(name,types[name])
        sec=sections[module]
        ledger += [f'### {module} · {name}','',f'Manuscript §{sec} · {kind} · line {line}','',
                   '| Manuscript premise | Lean binder or result | Status | Reason |','|---|---|---|---|']
        for arg in args+[result]:
            role,status,reason = explain(arg) if arg!=result else ('Conclusion' if kind=='theorem' else 'Codomain',
                'FAITHFUL','Elaborated result. See the cited module for the defining expression or proof.')
            out.writerow([name,kind,module,line,sec,arg,role,status,reason,types[name],receipts.get(name,'definition')])
            ledger.append('| '+' | '.join(s.replace('|','\\|') for s in [role,f'`{arg}`',status,reason])+' |')
        ledger.append('')
(ROOT/'ledger/paper-reference/Shapley1953.md').write_text('\n'.join(ledger))
print(f'{len(items)} declarations, {len(theorems)} theorem receipts, dependencies {sorted(deps)}')
