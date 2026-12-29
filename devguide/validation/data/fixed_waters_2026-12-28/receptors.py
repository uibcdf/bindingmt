"""Replay the fixed-water receptor API on the original 7U2Z preparation input."""

import argparse
import json
import runpy
from hashlib import sha256
from pathlib import Path

import numpy as np

import bindingmt as bmt

HERE = Path(__file__).resolve().parent
SHELL = HERE.parent / 'openplbind_7u2z_shell_2026-12-27'
prior = runpy.run_path(str(SHELL / 'shell.py'))
DRY = '275b8920023a157430c7bafaa8465ad3973b4f66592bbec7203147370e65c7db'
WET = '24328ca02d62b2ed25b05dd7bcf15fe5c33d8ebc3e0d0c3db3e3f363cf5aa448'
ONE = "chain_id=='H' and group_id=='556' and atom_type=='O'"
THREE = "group_type=='water'"


def load_system(data):
    """Reproduce only the modeled input, without running the previous preparation."""
    observed, indices, _, protein, _, dry = prior['inputs'](data)
    assert prior['sha'](dry) == DRY
    return prior['assemble'](observed, indices, protein)[0]


def check(data, out):
    source = load_system(data)
    previous = data / 'openplbind-7u2z-shell-20261227/evidence/confirmed/shell.pdbqt'
    assert prior['sha'](previous) == WET
    dry = bmt.prepare_receptor(source, state_id='dry', **prior['OPTIONS'])
    original = dry.to_pdbqt().encode()
    assert 'fixed_waters' not in dry.metadata and dry.n_atoms == 3408
    assert sha256(original).hexdigest() == DRY
    assert bmt.audit_preparation_charges(dry)['assessment'] == 'consistent'
    result = {'dry': dict(n_atoms=dry.n_atoms, sha256=DRY)}
    for name, selection, indices in [('H556', ONE, [1]), ('three', THREE, [0, 1, 2])]:
        receptor = bmt.prepare_receptor(
            source, state_id=name, fixed_waters=selection, **prior['OPTIONS']
        )
        assert receptor.n_atoms == dry.n_atoms + 3 * len(indices)
        for field in (
            'atom_names',
            'group_names',
            'group_ids',
            'charges',
            'atom_types',
        ):
            assert getattr(receptor, field)[: dry.n_atoms] == getattr(dry, field)
        angstrom = prior['angstrom']
        np.testing.assert_array_equal(
            angstrom(receptor.coordinates)[: dry.n_atoms], angstrom(dry.coordinates)
        )
        audit = bmt.audit_preparation_charges(receptor)
        assert (
            audit['assessment'] == 'consistent'
            and abs(audit['total_charge'] - 6) < 1e-10
        )

        fixed = receptor.to_dict()['metadata']['fixed_waters']
        assert fixed['selection'] == selection and len(fixed['sites']) == len(indices)
        for k, i in enumerate(indices):
            start = 5598 + 3 * i
            row = 3408 + 3 * k
            site = fixed['sites'][k]
            assert (site['oxygen_chain_id'], site['oxygen_group_id']) == (
                'H',
                prior['SHELL'][i],
            )
            assert int(site['oxygen_atom_id']) == 8365 + 3 * i
            assert site['input_atom_indices'] == list(range(start, start + 3))
            assert site['selected_atom_indices'] == list(
                range(5598 + 3 * k, 5601 + 3 * k)
            )
            assert site['prepared_atom_indices'] == list(range(row, row + 3))
            assert site['pdbqt_serials'] == list(range(row + 1, row + 4))
            np.testing.assert_array_equal(
                angstrom(receptor.coordinates)[row : row + 3],
                angstrom(
                    prior['column'](source, 'coordinates', site['input_atom_indices'])
                )[0],
            )
        text = receptor.to_pdbqt()
        raw = text.encode()
        if name == 'three':
            assert raw == previous.read_bytes()
            prior['check_waters'](
                receptor.atom_names[-9:],
                receptor.atom_types[-9:],
                receptor.charges[-9:],
                receptor.group_ids[-9:],
            )
        else:
            assert fixed['requested_atom_indices'] == [5601]
            assert receptor.group_ids[-3:] == [556] * 3
            (out / 'H556.pdbqt').write_bytes(raw)
        result[name] = dict(
            n_atoms=receptor.n_atoms,
            sha256=sha256(raw).hexdigest(),
            selection=selection,
            sites=fixed['sites'],
            readback=prior['readback'](text, receptor),
        )
    return result


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with assertions enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('local_data', type=Path)
    parser.add_argument('out', type=Path)
    args = parser.parse_args()
    args.out.mkdir()
    results = check(args.local_data, args.out)
    (args.out / 'receptors.json').write_text(
        json.dumps(results, indent=2, allow_nan=False) + '\n'
    )
    print({k: (v['n_atoms'], v['sha256']) for k, v in results.items()})
