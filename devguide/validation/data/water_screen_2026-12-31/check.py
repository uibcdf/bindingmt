"""Cross-check retained sites against both captured partners, without Vina."""

import argparse
import base64
import gzip
import json
import os
import re
import sys
from hashlib import sha256
from pathlib import Path

import molsysmt as msm
import pyunitwizard as puw
from pyunitwizard.record import QuantityRecord

import bindingmt as bmt


def distances(points, partner, frame=0):
    return puw.get_value(
        msm.structure.get_distances(
            points,
            molecular_system_2=partner,
            structure_indices_2=[frame],
            pbc=False,
            use_gpu=False,
            num_threads=1,
        ),
        to_unit='angstrom',
    )[0]


def check_partner(points, partner, rows, role, frame=0):
    # Include hydrogen rows in the full matrix and apply the physical
    # atom selections only after measuring every pair.
    matrix = distances(points, partner, frame)
    types, ids = msm.get(partner, element='atom', atom_type=True, atom_id=True)
    for suffix, selection in [
        ('', [j for j, element in enumerate(types) if element not in ('H', 'D', 'T')]),
        ('_n_or_o', [j for j, element in enumerate(types) if element in ('N', 'O')]),
    ]:
        for row, values in zip(rows, matrix, strict=True):
            witness = row['nearest_' + role + suffix]
            if not selection:
                assert witness is None
                continue
            j = min(selection, key=values.__getitem__)
            assert witness['atom_id'] == str(ids[j])
            assert witness['atom_type'] == types[j]
            assert witness['atom_index'] == j
            distance = QuantityRecord.from_dict(witness['distance']).to_quantity(
                field='bindingmt.water_sites.distance', unit='angstrom'
            )
            assert abs(puw.get_value(distance, to_unit='angstrom') - values[j]) < 1e-10
    heavy = [j for j, element in enumerate(types) if element not in ('H', 'D', 'T')]
    polar = [j for j, element in enumerate(types) if element in ('N', 'O')]
    return matrix[:, heavy].min(axis=1), (matrix[:, polar] <= 3.5).any(axis=1)


def cross_check(result, classification, screen, reference):
    provenance = result.to_dict()['provenance']
    raw = provenance['backend_output']['autodock4']['raw_pdbqt']
    projection = msm.form.string_pdbqt_text.read_hydrated_poses('pdbqt_text:' + raw)
    physical = projection['physical_pdbqt_text']
    receptor = (
        'pdbqt_text:'
        + base64.b64decode(
            provenance['backend_artifacts']['receptor']['content_base64']
        ).decode()
    )
    summary = []
    if reference:
        assert screen['classification_sha256'] == reference['classification_sha256']
    for frame, (pose, original) in enumerate(
        zip(screen['poses'], classification['poses'], strict=True)
    ):
        retained = [s for s in original['sites'] if s['status'] == 'retained']
        serials = [s['serial'] for s in retained]
        rows = pose['sites']
        assert serials == [r['serial'] for r in rows]
        assert pose['pose_id'] == original['pose_id'] == 'pose_' + pose['model_id']
        assert pose['rank'] == original['rank']
        points = puw.quantity([[s['coordinates_nm'] for s in retained]], 'nm')
        rd, rn = check_partner(points, receptor, rows, 'receptor')
        ld, ln = check_partner(points, physical, rows, 'ligand', frame)
        pair = distances(points, points)
        observed = []
        if reference:
            ref = reference['poses'][frame]
            assert (
                ref['pose_id'] == pose['pose_id'] and ref['retained_serials'] == serials
            )
            observed = ref['matches']
        for i, (row, site) in enumerate(zip(rows, retained, strict=True)):
            assert row['provider_label'] == site['provider_label']
            assert (
                row['overlap_name_eligible'] is site['overlap_name_eligible'] is False
            )
            others = [s for j, s in enumerate(serials) if i != j and pair[i, j] <= 2.03]
            assert row['overlapping_serials'] == others
            conflicts = [
                name
                for name, test in [
                    ('ligand', ld[i] < 2.03),
                    ('receptor', rd[i] <= 2.03),
                    ('retained_site', others),
                ]
                if test
            ]
            assert row['overlaps'] == conflicts
            assert row['near_both'] is bool(ln[i] and rn[i])
            assert row['bridge_candidate'] is bool(ln[i] and rn[i] and not conflicts)
        summary.append(
            dict(
                pose_id=pose['pose_id'],
                rank=pose['rank'],
                retained=serials,
                overlaps=[
                    dict(
                        serial=r['serial'],
                        with_partners=r['overlaps'],
                        other_serials=r['overlapping_serials'],
                    )
                    for r in rows
                    if r['overlaps']
                ],
                near_both=[r['serial'] for r in rows if r['near_both']],
                candidates=[r['serial'] for r in rows if r['bridge_candidate']],
                oxygen_matches=observed if reference else None,
            )
        )
    assert (
        sum(len(s['retained']) for s in summary) == classification['counts']['retained']
    )
    return summary


def write(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + '\n')


def read(root, name):
    manifests = {
        'iep-transfer-20261229': 'e8f89d12c32145423cc969fee4ea6423e3f3258242f331575854d6c0be4c738c',
        'water-sites-20261229': 'd02e2e3c0585ca5019433675e1540c42942623fce4fa1c46e7f7fa0eed0e14a4',
        'ad4-adapter-20261229': 'b0f7fdd49c9b810b3c979b79bf1933963e6511459200efc9a98ce445a2a2ea2e',
    }
    manifest = (root / 'SHA256SUMS').read_bytes()
    assert sha256(manifest).hexdigest() == manifests[root.name]
    data = (root / name).read_bytes()
    assert f'{sha256(data).hexdigest()}  ./{name}' in manifest.decode().splitlines()
    return json.loads(gzip.decompress(data) if name.endswith('.gz') else data)


def replay(data, destination):
    sys.modules['vina'] = None
    destination.mkdir()
    iep = data / 'iep-transfer-20261229'
    summary = []
    for entry, seed in [('1UW6', 123), ('1IEP', 123), ('1IEP', 124), ('1IEP', 125)]:
        if entry == '1UW6':
            record = read(data / 'ad4-adapter-20261229', 'results/hydrated.json.gz')
            classification = read(data / 'water-sites-20261229', 'results/sites.json')
            reference = None
        else:
            record = read(iep, f'results/hydrated-{seed}.json.gz')
            classification = read(iep, f'analysis/classification-{seed}.json')
            reference = read(iep, f'analysis/water-{seed}.json')
        original = json.dumps(classification)
        result = bmt.DockingResult.from_dict(record)
        screen = bmt.screen_water_sites(result, classification)
        assert json.dumps(classification) == original and result.to_dict() == record
        poses = cross_check(result, classification, screen, reference)
        write(destination / f'{entry}-{seed}.json', screen)
        summary.append(
            dict(entry=entry, seed=seed, counts=classification['counts'], poses=poses)
        )
        print(entry, seed, poses)
    write(destination / 'observations.json', summary)
    book = (
        Path(__file__).resolve().parents[4]
        / 'examples/binding_cases/screen_water_sites.md'
    )
    os.environ['IEP_ARCHIVE'] = str(iep)
    cells = re.findall(r'```python\n(.*?)\n```', book.read_text(), re.S)
    assert len(cells) == 3
    workspace = {}
    for cell in cells:
        exec(compile(cell, str(book), 'exec'), workspace)
    assert workspace['screen'] == json.loads(
        (destination / '1IEP-123.json').read_bytes()
    )
    assert sys.modules['vina'] is None


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep validation assertions enabled.')
    parser = argparse.ArgumentParser()
    parser.add_argument('data', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    replay(args.data.resolve(), args.destination.resolve())
