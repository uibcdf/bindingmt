"""Freeze an outcome-independent order within published bridge-count strata."""

import importlib.util
import json
import shutil
import sys
import tarfile
from collections import Counter
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

import molsysmt as msm
import pyunitwizard as puw

S1 = '5494932d4944c392cbd345c3ae1fe887987c6e5c6f49cb69d5cc3a4cf5e7f6ef'
BASE = 'Supplementary_Materials/'
OLD = Path(__file__).resolve().parent.parent
EXCLUDED = {'1UW6', '1IEP', '7U2Z', '3PTB', '181L', '187L', '3K97'}


def digest(data):
    return sha256(data).hexdigest()


def select(rows):
    assert len(rows) == 219 and len({r[0] for r in rows}) == 218
    assert len({tuple(r[:3]) for r in rows}) == len(rows)
    assert not EXCLUDED.intersection(r[0].upper() for r in rows)
    ordered = {}
    seen = set()
    for count in range(3):
        candidates = [r for r in rows if min(int(r[4]), 2) == count]

        def code(r):
            return '/'.join([r[0], r[2], r[1]])

        total = 0
        for row in sorted(candidates, key=lambda r: digest(code(r).encode('ascii'))):
            if row[0] in seen:
                continue
            seen.add(row[0])
            ordered[code(row)] = dict(
                order_sha256=digest(code(row).encode('ascii')),
                local=int(row[3]),
                bridges=int(row[4]),
            )
            total += 1
            if total == 2:
                break
        assert total == 2
    return ordered


def inventory(file):
    assert digest(file.read_bytes()) == S1
    with tarfile.open(file) as archive:

        def member(key):
            return archive.extractfile(BASE + key).read()

        rows = [
            x.split()
            for x in member('docking_tests/final_test_set.txt')
            .decode()
            .splitlines()[1:]
        ]
        proofs = {}
        inputs = {}
        for key in [
            'provided_protocol/dock_with_placewaters.xml',
            'provided_protocol/dock_with_placewaters.flags',
            'docking_tests/rl_pw/scripts/placewaters.xml',
            'docking_tests/rl_pw/scripts/placewaters.flags',
            'docking_tests/rl_pw/scripts/hires.xml',
            'docking_tests/rl/scripts/rl.xml',
        ]:
            data = member(key)
            proofs[key] = digest(data)
            if key.endswith('flags'):
                flags = next(
                    s
                    for s in data.decode().splitlines()
                    if s.startswith('-parser:script_vars')
                )
                settings = dict(pair.split('=') for pair in flags.split()[1:])
                assert settings == dict(
                    res='0.15',
                    cutoff='1.5',
                    group='3.75',
                    merge='3.0',
                    nho='5.0',
                    nhi='1.5',
                )
        for suffix in ('', '_4CD.native', '_localwaters', '_bridgingwaters'):
            key = f'provided_protocol/3K97_A{suffix}.pdb'
            inputs[suffix] = member(key)
            proofs[key] = digest(inputs[suffix])
    return dict(
        archive_sha256=S1,
        members=proofs,
        flags=settings,
        rows=len(rows),
        pdb_ids=len({r[0] for r in rows}),
        bridge_counts=dict(sorted(Counter(int(r[4]) for r in rows).items())),
        selection=select(rows),
    ), inputs


def benchmark(files):
    with TemporaryDirectory() as tmp:
        systems = []
        for suffix, data in files.items():
            p = Path(tmp) / ('source' + suffix + '.pdb')
            # The protocol exports include unterminated TER and CONECT fragments.
            # Complete only the PDB file boundary on the disposable read copy.
            p.write_bytes(data if data.rstrip().endswith(b'END') else data + b'END\n')
            systems.append(msm.convert(str(p), to_form='molsysmt.MolSys'))
    rec, lig, local, bridge = systems
    sizes = [msm.get(s, n_atoms=True) for s in systems]
    assert sizes == [1653, 23, 11, 2]

    def water_axis(s):
        elements, groups = msm.get(s, element='atom', atom_type=True, group_id=True)
        assert set(elements) == {'O'}
        return [int(g) for g in groups]

    labels = water_axis(local)
    truth = water_axis(bridge)
    assert len(set(labels)) == len(labels)
    indexes, d = msm.structure.get_minimum_distances(
        bridge, molecular_system_2=local, as_entity=False, pbc=False
    )
    assert [labels[i] for i in indexes[0]] == truth
    assert max(puw.get_value(d, to_unit='angstrom')[0]) < 1e-10
    result = []
    for s in (rec, lig):
        selected = msm.select(s, selection='atom_type=="N" or atom_type=="O"')
        _, d = msm.structure.get_minimum_distances(
            local,
            molecular_system_2=s,
            selection_2=selected,
            as_entity=False,
            pbc=False,
        )
        result.append(puw.get_value(d, to_unit='angstrom')[0])
    return dict(
        atoms=sizes,
        local=labels,
        bridging=truth,
        nearest_polar_angstrom=[
            dict(group=g, protein=float(a), ligand=float(b))
            for g, a, b in zip(labels, *result, strict=True)
        ],
        near_both=[
            g for g, a, b in zip(labels, *result, strict=True) if max(a, b) <= 3.5
        ],
    )


def development(data):
    # Reopen each native ordering. Different protocols stay in separate strata.
    paths = {
        '1UW6': (
            OLD / 'nct_2026-12-28/effort-8.json',
            '11cb0e8b046b37c3aa4c01a0c3551502a94761a27446659094d0fe22b17e221b',
        ),
        '1IEP': (
            data / 'iep-transfer-20261229/analysis/ligand.json',
            '40ffc89ceb754566a4fa6606a47d5b3a806997e090012e359680d743b1d05592',
        ),
        '7U2Z': (
            data / 'openplbind-7u2z-pairs-20261227/study/read-search.json',
            '4fee4c4eeb680dd5dc6e2a56a7e61b9940215acf65a57f531ee127d52425ef85',
        ),
    }
    targets = {}
    for code, (path, expected) in paths.items():
        raw = path.read_bytes()
        assert digest(raw) == expected
        doc = json.loads(raw)
        fixed = code == '7U2Z'
        seeds = range(7127, 7131) if fixed else range(123, 126)
        cap = 5 if fixed else 2
        rows = []
        for seed in seeds:
            for arm in ('dry', 'wet' if fixed else 'hydrated'):
                group = doc['arms'][f'{seed}-{arm}'] if fixed else doc[arm][str(seed)]
                poses = group['poses']
                assert [p['rank'] for p in poses] == list(range(1, len(poses) + 1))
                rmsds = [p['rmsd_angstrom' if fixed else 'rmsd'] for p in poses]
                assert all(
                    p['recovered'] == (d <= 2.0)
                    for p, d in zip(poses, rmsds, strict=True)
                )
                rows.append(
                    dict(
                        seed=seed,
                        arm=arm,
                        returned=len(poses),
                        short=len(poses) < cap,
                        first=rmsds[0],
                        best=min(rmsds),
                    )
                )
        targets[code] = dict(input_sha256=expected, cap=cap, rows=rows)
    return targets


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep validation assertions enabled.')
    out, files = inventory(Path(sys.argv[1]))
    print(list(out['selection']))
    out['3K97'] = benchmark(files)
    print(out['3K97']['bridging'], out['3K97']['near_both'])
    out['development'] = development(Path(sys.argv[2]))
    out['available'] = {
        k: shutil.which(k) is not None
        for k in (
            'gold_auto',
            'rosetta_scripts',
            'rosetta_scripts.default.linuxgccrelease',
        )
    }
    out['available'].update(
        {k: importlib.util.find_spec(k) is not None for k in ('ccdc', 'pyrosetta')}
    )
    Path(sys.argv[3]).write_text(json.dumps(out, indent=2, allow_nan=False) + '\n')
