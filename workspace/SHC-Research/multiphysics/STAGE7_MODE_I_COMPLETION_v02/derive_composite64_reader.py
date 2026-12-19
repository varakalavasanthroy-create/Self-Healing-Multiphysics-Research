"""Create the same native readback checks at the frozen 64-child level."""
from pathlib import Path
import hashlib
import json

here = Path(__file__).resolve().parent
source = here / 'read_composite_native.py'
text = source.read_text(encoding='utf8')
for a, b in [('COMPOSITE16', 'COMPOSITE64'), ('Composite16', 'Composite64'),
             ('14096', '56384'), ('16*parent[', '64*parent['),
             ('np.repeat(parent_ids, 16)', 'np.repeat(parent_ids, 64)'),
             ('np.arange(1, 17)', 'np.arange(1, 65)'),
             ('reshape(-1,16)', 'reshape(-1,64)'),
             ('sixteen native triangular', 'sixty-four native triangular')]:
    assert a in text, a
    text = text.replace(a, b)
target = here / 'read_composite64_native.py'
with target.open('x', encoding='utf8', newline='\n') as f:
    f.write(text)
def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()
with (here / 'COMPOSITE64_READER_DERIVATION.json').open('x', encoding='utf8') as f:
    json.dump({'source_sha256': digest(source), 'derived_sha256': digest(target),
               'status': 'READBACK_WORKER_PREPARED_NO_NUMERICAL_RESULTS',
               'same_frozen_EOS_mass_work_gap_and_virgin_checks': True}, f, indent=2)
print(target)
