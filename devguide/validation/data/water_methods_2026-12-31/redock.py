"""Hold one selected O,H,H pose fixed and run the three registered arms."""

import json
import sys
from hashlib import sha256
from pathlib import Path

import molsysmt as msm
import numpy as np
import pyunitwizard as puw
from control import DRY, FIXED, OPTIONS, PROBES, SEEDS, ligand, read, search
from pyunitwizard.record import QuantityRecord

import bindingmt as bmt


def selection(folder):
    probes = [read(folder / f'probe-{seed}.json.gz') for seed in PROBES]
    report = bmt.select_water_probe_site(probes)
    assert report['conditions']['receptor_sha256'] == DRY
    print(report['status'])
    return report


def modeled(source, selected):
    # Borrow only the explicit HOH graph and residue hierarchy. Replace
    # all three positions and identifiers before merging with the receptor.
    water = msm.extract(source, selection=[5598, 5599, 5600])
    coords = QuantityRecord.from_dict(selected['coordinates']).to_quantity(
        field='bindingmt.water_probe.coordinates', unit='angstrom'
    )
    msm.set(
        water,
        element='atom',
        coordinates=coords[None, :, :],
        atom_id=['8374', '8375', '8376'],
        atom_name=['O', 'H1', 'H2'],
    )
    msm.set(water, element='group', group_id=['900'], group_name=['HOH'])
    assert list(msm.get(water, element='atom', group_id=True)) == ['900'] * 3
    joined = msm.merge([source, water], return_report=True)
    merged = joined['molecular_system']
    assert joined['report']['occurrences'][1]['atom_correspondence'] == [
        [0, 5607],
        [1, 5608],
        [2, 5609],
    ]
    assert (
        list(
            msm.get(merged, element='atom', selection=[5607, 5608, 5609], group_id=True)
        )
        == ['900'] * 3
    )
    assert [5607, 5608, 5609] in msm.physchem.get_water_sites(merged)[
        'water_atom_indices'
    ].tolist()
    return merged, coords


def receptors(data, report):
    source = FIXED['load_system'](data)
    requested = {'dry': None, 'observed': FIXED['ONE']}
    if report['selected']:
        source, coordinates = modeled(source, report['selected'])
        requested['predicted'] = [5607]
    result = {}
    for name, sites in requested.items():
        rec = bmt.prepare_receptor(source, state_id=name, fixed_waters=sites, **OPTIONS)
        digest = sha256(rec.to_pdbqt().encode()).hexdigest()
        print(name, rec.n_atoms, digest)
        assert bmt.audit_preparation_charges(rec)['assessment'] == 'consistent'
        if name == 'dry':
            assert digest == DRY
        else:
            (site,) = rec.metadata['fixed_waters']['sites']
            assert site['input_atom_indices'][0] == (
                5601 if name == 'observed' else 5607
            )
            assert rec.n_atoms == 3411
            if name == 'predicted':
                np.testing.assert_allclose(
                    puw.get_value(
                        rec.coordinates[site['prepared_atom_indices'], :],
                        to_unit='angstrom',
                    ),
                    puw.get_value(coordinates, to_unit='angstrom'),
                    atol=1e-10,
                    rtol=0,
                )
        result[name] = rec
    return result


def redock(data, folder):
    report = selection(folder)
    prepared = receptors(data, report)
    partner = ligand(data)
    with (folder / 'selection.json').open('x') as stream:
        json.dump(report, stream, allow_nan=False, indent=2)
    for seed in SEEDS:
        for arm, rec in prepared.items():
            search(rec, partner, arm, seed, folder)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    redock(Path(sys.argv[1]), Path(sys.argv[2]))
