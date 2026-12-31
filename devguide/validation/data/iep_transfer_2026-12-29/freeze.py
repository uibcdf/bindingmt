"""Register the first independent Vina map set before any paired searches."""

import json
import sys
from hashlib import sha256
from pathlib import Path

import molsysmt as msm
import numpy as np
import pyunitwizard as puw
from pyunitwizard.record import QuantityRecord

import bindingmt as bmt
from bindingmt.engines.vina import VINA_BOX_DECIMALS, _vina_box
from bindingmt.water_probes import _box_position

HERE = Path(__file__).resolve().parent
NAMES = {
    '1iep.pdb': '577386b4b8bc58a570facba0c8a843386842caef5ed7b60106c685d0f68d4218',
    '1iep_receptor.pdbqt': 'f13cf3b36f61d87c3b58983e0b8ecf1c3456a685eb86dfe9ccfb139c7bdc2586',
    '1iep_ligand.sdf': '051b8742c32adc05c07fb486a4e7c9327f84e131cee33ac4e6a568d07553eb38',
    'hydrated.pdbqt': '2a50d225f6321f5abe259fc1c2b2a63a8e4ef5b23ebb0eafe4c382e5e241ce7d',
    '1iep_receptor.W.map': '8ee9325d57015e9bdd4fac873aceab824df4aed3116e2c0ab58139aea46d83fe',
}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def atom(system, key):
    return np.asarray(msm.get(system, element='atom', **{key: True}))


def labels(system):
    return list(
        zip(
            *(
                atom(system, key).tolist()
                for key in ('chain_id', 'group_id', 'group_name', 'atom_name')
            ),
            strict=True,
        )
    )


def xyz(system):
    return msm.get(system, element='atom', coordinates=True)


def angstrom(values):
    return puw.get_value(values, to_unit='angstrom')


def search_box(maps):
    def length(key):
        return QuantityRecord.from_dict(maps['grid'][key]).to_quantity(
            field='bindingmt.autodock4.' + key, unit='angstrom'
        )

    return bmt.BoxRegion(center=length('center'), size=length('size'))


def register(folder):
    for name, checksum in NAMES.items():
        assert digest(folder / name) == checksum
    original = folder / '1iep.pdb'
    ligand = folder / '1iep_ligand.sdf'
    receptor = folder / '1iep_receptor.pdbqt'
    hydrated = msm.form.file_pdbqt.read_hydrated_poses(folder / 'hydrated.pdbqt')
    physical = hydrated['physical_pdbqt_text']
    projection = hydrated['report']
    assert len(projection['poses']) == 1
    sites = projection['poses'][0]['sites']
    assert len(sites) == 9
    maps = bmt.validate_autodock4_maps(
        folder / '1iep_receptor',
        receptor_pdbqt=receptor,
        ligand_types=atom(physical, 'atom_ff_type').tolist(),
        hydrated=True,
    )
    assert len(maps['map_types']) == 18
    c, s = _vina_box(search_box(maps))
    box = dict(center=c, size=s, unit='angstrom', rounding_decimals=VINA_BOX_DECIMALS)
    deposited = msm.convert(str(original), to_form='molsysmt.MolSys')
    rec = msm.convert(str(receptor), to_form='molsysmt.MolSys')
    sdf = msm.convert(
        str(ligand),
        to_form='molsysmt.MolSys',
        stereo_engine='rdkit',
        discard_properties=True,
    )
    keys = labels(deposited)
    rec_keys = labels(rec)
    assert all(
        k[0] == 'A' and not msm.element.group.water.is_water(k[2]) for k in rec_keys
    )
    # Matching labels with identical coordinates verify the existing receptor frame.
    anchors = [i for i, k in enumerate(rec_keys) if k[3] == 'CA']
    assert len(anchors) == 274 and len(set(rec_keys[i] for i in anchors)) == 274
    assert all(keys.count(rec_keys[i]) == 1 for i in anchors)
    source = [keys.index(rec_keys[i]) for i in anchors]
    x = xyz(deposited)
    assert x.shape == (1, 4710, 3)
    np.testing.assert_allclose(
        angstrom(xyz(rec))[0, anchors], angstrom(x)[0, source], rtol=0, atol=1e-6
    )
    oxygen = []
    group = []
    for i, k in enumerate(keys):
        if k[2] not in ('STI', 'HOH'):
            continue
        pos = _box_position(x[0, i], box)
        if pos == 'outside':
            continue
        if k[2] == 'STI':
            group.append(i)
        elif k[3] == 'O':
            oxygen.append(
                dict(atom_index=i, chain=k[0], group_id=k[1], box_position=pos)
            )
    assert len(oxygen) == 15
    assert len(group) == 37 and {keys[i][:3] for i in group} == {('A', '201', 'STI')}
    assert group == [i for i, k in enumerate(keys) if k[:3] == ('A', '201', 'STI')]
    # This control was supplied in the deposited frame. Test the declared
    # input axis before search. Never use predicted poses to choose a mapping.
    types = atom(physical, 'atom_type')
    heavy = np.flatnonzero(types != 'H')
    assert len(types) == 40 and len(heavy) == 37
    kwargs = dict(pbc=False, use_gpu=False, num_threads=1)
    ds = msm.structure.get_distances(
        xyz(physical), molecular_system_2=xyz(sdf), **kwargs
    )
    rows, sdf_axis = np.nonzero(angstrom(ds)[0] < 0.001)
    assert rows.tolist() == list(range(40)) and len(set(sdf_axis)) == 40
    np.testing.assert_array_equal(types, atom(sdf, 'atom_type')[sdf_axis])
    dt = msm.structure.get_distances(
        xyz(physical)[:, heavy, :],
        molecular_system_2=deposited,
        selection_2=group,
        **kwargs,
    )
    rows, local = np.nonzero(angstrom(dt)[0] < 0.001)
    assert rows.tolist() == list(range(37)) and sorted(local) == list(range(37))
    axis = [group[i] for i in local]
    np.testing.assert_array_equal(types[heavy], atom(deposited, 'atom_type')[axis])
    serials = projection['physical_atom_serials']
    return dict(
        source='https://www.rcsb.org/structure/1IEP',
        entry='1IEP',
        basis='First independent example in pinned Vina example/*/solution map sets by path.',
        upstream_vina='bb64e5e26b520569a86360d69248069b5e665b3f',
        upstream_meeko='f1718c20e5af149d98859918ceda62e63179864c',
        bindingmt='69d88cc557c39a9027f72260fbaf8d3111451a2e',
        molsysmt='1e838a157f6e836517a00f7f5cd8987281cd4eb1',
        dry_script_sha256='ed6b77ab827aacbe7b8424f26ff1adfc5cd7b6a4dec1ad700827ec9e6b2e5a7c',
        input_sha256=NAMES,
        maps=maps,
        box=box,
        receptor=dict(chain='A', ca_indices=anchors, deposited_ca_indices=source),
        ligand=dict(
            identity='STI A/201',
            physical_sha256=projection['physical_sha256'],
            physical_serials=serials,
            physical_to_sdf=sdf_axis.tolist(),
            heavy_indices=heavy.tolist(),
            reference_indices=axis,
            reference_names=[keys[i][3] for i in axis],
            sdf_formal_charge=int(sum(atom(sdf, 'formal_charge'))),
            generated_serials=[site['serial'] for site in sites],
        ),
        waters=oxygen,
        protocol=dict(
            backend_version='1.2.7',
            seeds=[123, 124, 125],
            arms=['dry', 'hydrated'],
            settings=dict(
                cpu=1,
                scoring='ad4',
                exhaustiveness=8,
                n_poses=2,
                energy_range='3 kcal/mol',
                capture_backend_inputs=True,
            ),
            rmsd_cutoff='2 angstrom',
            top_n=[1, 2],
            order='native',
            fit=False,
            symmetry=False,
            water_cutoff='1.5 angstrom',
            water_rule='retained only, mutual nearest, first local tie',
        ),
    )


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep validation assertions enabled.')
    plan = register(Path(sys.argv[1]).resolve())
    target = Path(sys.argv[2])
    with target.open('x') as out:
        json.dump(plan, out, indent=2, allow_nan=False)
        out.write('\n')
    print('Registered', digest(target), plan['box'], plan['ligand'], plan['waters'])
