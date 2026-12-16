"""Academic fixture metadata only: no CAD imports in the server process."""
import json
from pathlib import Path
from orthoforge.domain.fixtures import ALL_FIXTURES

SPECIFICATIONS=json.loads((Path(__file__).resolve().parents[1]/'fixtures'/'RVCE-ACADEMIC-SPECIFICATIONS.json').read_text(encoding='utf-8'))
ACADEMIC_FIXTURES={fid:{k:spec[k] for k in ('name','dimensions','volume','construction','figure','category','difficulty','objective','reconstruction_status','front')} for fid,spec in SPECIFICATIONS.items()}
CATALOGUE={**ALL_FIXTURES,**ACADEMIC_FIXTURES}
AVAILABLE=tuple(CATALOGUE)
