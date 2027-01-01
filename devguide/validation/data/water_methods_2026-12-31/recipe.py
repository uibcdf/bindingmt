"""Run all cookbook cells offline after checking the archive."""

import re
import sys
from hashlib import sha256
from pathlib import Path

import molsysmt as msm
from control import DRY, FIXED, OPTIONS

import bindingmt as bmt
from bindingmt._private.smonitor import ArgumentError

HERE = Path(__file__).resolve().parent
BOOK = HERE.parents[3] / 'examples/binding_cases/water_recovery.md'


def check():
    sys.modules['vina'] = None
    scope = {}
    blocks = re.findall(r'```python\n(.*?)\n```', BOOK.read_text(), re.S)
    assert len(blocks) == 4
    for code in blocks:
        exec(compile(code, str(BOOK), 'exec'), scope)
    assert scope['site']['seed'] == 101
    assert scope['report']['counts']['first']['neither'] == 3
    # Also exercise the function in the preparative cell.
    source = FIXED['load_system'](scope['data'])
    template = msm.extract(source, selection=[5598, 5599, 5600])
    msm.set(
        template,
        element='atom',
        atom_id=['8374', '8375', '8376'],
        atom_name=['O', 'H1', 'H2'],
    )
    msm.set(template, element='group', group_id=['900'], group_name=['HOH'])
    dry, predicted = scope['prepare_pair'](source, template, scope['xyz'], OPTIONS)
    assert sha256(dry.to_pdbqt().encode()).hexdigest() == DRY
    assert (
        sha256(predicted.to_pdbqt().encode()).hexdigest()
        == scope['report']['inputs']['water']['receptor_sha256']
    )
    # This arm has one complete water, but the wrong O,H,H coordinates.
    pair = {123: dict(dry=scope['dry'][123], water=scope['load']('observed', 123))}
    try:
        bmt.compare_water_recovery(
            pair,
            scope['reference'],
            water_method='predicted',
            pose_atom_indices=range(25),
            rmsd_cutoff='2 angstrom',
            probe_options=scope['options'],
        )
    except ArgumentError as exc:
        assert 'selected probe pose' in str(exc)
    else:
        raise AssertionError('Wrong water accepted')
    print('Verified all four cells, receptor bytes and the rejected substitution.')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
