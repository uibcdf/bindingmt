"""Run the independent upstream control in its own DockQ 2.1.3 environment."""

import json
import sys
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path

from DockQ.DockQ import load_PDB, run_on_all_native_interfaces


def compare(root):
    assert version('dockq') == '2.1.3'
    for case in ('tctim', '1ycr'):
        path = root / case
        inputs = [path / name for name in ('model.pdb', 'reference.pdb')]
        receipt = dict(
            dockq_version=version('dockq'),
            length_unit='angstrom',
            input_sha256={f.name: sha256(f.read_bytes()).hexdigest() for f in inputs},
            assignments={},
        )
        for name, order in [('fixed', 'AB'), ('swapped', 'BA')]:
            if case == '1ycr' and name == 'swapped':
                continue
            model, native = [load_PDB(str(f)) for f in inputs]
            scores, _ = run_on_all_native_interfaces(
                model, native, chain_map=dict(zip('AB', order))
            )
            record = scores['AB']
            print(case, name, record, flush=True)
            receipt['assignments'][name] = record
        (path / 'upstream.json').write_text(
            json.dumps(receipt, allow_nan=False, indent=2) + '\n'
        )


if __name__ == '__main__':
    compare(Path(sys.argv[1]))
