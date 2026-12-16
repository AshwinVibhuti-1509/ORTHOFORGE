"""Release inventory and SHA-256 check, with explicit runtime exclusions."""
from pathlib import Path,PurePosixPath
import hashlib,json,re,sys
ROOT=Path(__file__).resolve().parents[1]
EXCLUDED={'.venv','runtime-evidence','__pycache__','.git'}
def safe(name):
    p=PurePosixPath(name)
    if p.is_absolute() or not p.parts or any(x in ('','.','..') for x in name.split('/')) or any(c in name for c in ('\\',':','\x00')) or any(x.endswith((' ','.')) for x in p.parts):raise ValueError('Unsafe manifest path '+repr(name))
    return p

def verify(root=ROOT):
    records={};folded=set()
    for entry in (root/'SHA256SUMS.txt').read_text(encoding='utf-8').splitlines():
        digest,sep,name=entry.partition('  ')
        if not sep or not re.fullmatch('[0-9a-f]{64}',digest):raise ValueError('Malformed hash record')
        safe(name)
        if name.casefold() in folded:raise ValueError('Duplicate manifest path')
        folded.add(name.casefold());records[name]=digest
    manifest=json.loads((root/'RELEASE-MANIFEST.json').read_text(encoding='utf-8'))
    members=manifest['payload']
    if len(members)!=len(set(x.casefold() for x in members)) or set(members)!=set(records):raise ValueError('Inventory disagreement')
    actual=set()
    for p in root.rglob('*'):
        rel=p.relative_to(root)
        if any(x in EXCLUDED for x in rel.parts):continue
        if p.is_symlink():raise ValueError('Unexpected linked entry '+str(rel))
        if p.is_file() and rel.as_posix()!='SHA256SUMS.txt':actual.add(rel.as_posix())
    if actual!=set(records):raise ValueError(f'Inventory mismatch: missing {set(records)-actual}; unexpected {actual-set(records)}')
    for name,digest in records.items():
        p=root/safe(name)
        if hashlib.sha256(p.read_bytes()).hexdigest()!=digest:raise ValueError('Hash mismatch: '+name)
    print(f'Package integrity PASS: {len(records)} payload files')
    return len(records)
if __name__=='__main__':
    try:verify()
    except (OSError,ValueError,KeyError) as e:print('Package verification failed:',e,file=sys.stderr);sys.exit(1)
