from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
root=Path(r'C:\Users\Aseem Dubey\Documents\Codex\2026-10-18\can\outputs\rfp-evaluation-app')
out=Path(r'C:\Users\Aseem Dubey\Documents\Codex\2026-10-18\can\outputs\Agentic_RFP_Evaluation_Solution.zip')
if out.exists(): raise SystemExit('ZIP already exists; will not overwrite it.')
with ZipFile(out,'w',ZIP_DEFLATED) as z:
    for p in root.rglob('*'):
        if p.is_file() and '__pycache__' not in p.parts and p.suffix != '.pyc': z.write(p,p.relative_to(root.parent))
print(out, out.stat().st_size)
