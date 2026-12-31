"""Reopen the three independent 1IEP evaluations with no search backend."""

import sys
from pathlib import Path

import molsysmt as msm
from recording import capture, compare
from states import BASE, digest, read, write

import bindingmt as bmt


def trace(data):
    plan = read(BASE.parent / 'iep_transfer_2026-12-29' / 'protocol.json')
    file = data / 'iep-transfer-20261229/inputs/1iep.pdb'
    assert digest(file) == plan['input_sha256']['1iep.pdb']
    crystal = msm.convert(str(file), to_form='molsysmt.MolSys')
    kwargs, expected = compare(data)
    cases = {}
    for seed in plan['protocol']['seeds']:
        name = f'1IEP-{seed}'
        run = kwargs['water_runs'][name]
        request = dict(
            result=run['result'],
            classification=run['classification'],
            reference=crystal,
            selection=[r['atom_index'] for r in plan['waters']],
            site_cutoff=plan['protocol']['water_cutoff'],
            reference_info=dict(entry=plan['entry'], sha256=digest(file)),
        )
        receipt = capture(bmt.evaluate_water_sites, request, run['evaluation'])
        assert receipt['parameters']['site_cutoff_angstrom'] == 1.5
        summary = receipt['summary']
        assert summary['reference_oxygens'] == len(plan['waters'])
        assert (
            summary['classification_sha256']
            == run['evaluation']['classification_sha256']
        )
        print(name, summary['site_occurrences'])
        cases[name] = receipt
    panel = capture(bmt.compare_water_docking, kwargs, expected)
    assert panel['parameters']['overlap_cutoff_angstrom'] == 2.03
    assert panel['parameters']['contact_cutoff_angstrom'] == 3.5
    cases['comparison'] = panel
    return cases


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep checks enabled.')
    sys.modules['vina'] = None
    write(Path(sys.argv[2]), trace(Path(sys.argv[1])))
