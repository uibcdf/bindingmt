"""Check two assembly transports and a model with missing observations using MolSysMT."""

import argparse
from hashlib import sha256
from pathlib import Path

import molsysmt as msm
import numpy as np
from molsysmt.native import Structures


def atom_records(mol, key='chain_id'):
    pdb = msm.convert(mol, to_form='string:pdb_text', pdb_chain_id=key)
    rows = [r for r in pdb.splitlines() if r.startswith('ATOM  ')]
    assert len(rows) == msm.get(mol, n_atoms=True)
    return ('\n'.join(rows) + '\nEND\n').encode('ascii'), list(
        dict.fromkeys(r[21] for r in rows)
    )


def main(raw, model, output):
    output.mkdir(parents=True)
    for code, checksum in [
        ('1TCD', 'bbf9b41aafead964ac35a0d39ac63a1cf6c8cfc6a96bfd891e555edaa924c412'),
        ('1TPD', '71885dbb7c2d51b003aeab2155b4801fcc2723dced70a1aa9f36a2cb83ee85b6'),
    ]:
        mol = msm.convert(str(raw / (code + '.bcif.gz')), to_form='molsysmt.MolSys')
        assembly = msm.build.make_bioassembly(mol, bioassembly='1', return_report=True)
        heavy = msm.extract(
            assembly['molecular_system'],
            selection='molecule_type=="protein" and atom_type!="H"',
        )
        data, ids = atom_records(heavy)
        assert ids == ['A', 'B'] and sha256(data).hexdigest() == checksum
        if code == '1TPD':
            assert atom_records(heavy, 'chain_name')[1] == ['A']
        else:
            apart = msm.structure.translate(
                heavy,
                selection='chain_index==1',
                translation=msm.pyunitwizard.quantity([[[30.0, 0.0, 0.0]]], 'nm'),
            )
            (output / 'apart.pdb').write_bytes(atom_records(apart)[0])
            assert atom_records(heavy)[0] == data

    checksum = 'fd84551b13c89c024c0110f188b86c582fd17f42ed8de44de428373196cabbf4'
    assert sha256(model.read_bytes()).hexdigest() == checksum
    original = msm.h5msm.read(str(model))
    indices = msm.select(original, selection='atom_type!="H"')
    heavy = msm.extract(original, selection=indices, structure_indices=[0])
    fields = msm.get(original, element='atom', occupancy=True).copy()
    missing = np.isnan(msm.get(heavy, element='atom', occupancy=True)).sum()
    assert missing > 0
    xyz = msm.pyunitwizard.get_value(
        msm.get(original, element='atom', coordinates=True), to_unit='nm'
    ).copy()
    try:
        atom_records(heavy)
    except msm.NotCompatibleConversionError:
        pass
    else:
        raise AssertionError('Unexpected serialization of nonfinite observations.')
    topology, states = msm.convert(
        heavy, to_form=['molsysmt.Topology', 'molsysmt.ChemicalStates']
    )
    positions = msm.get(heavy, element='atom', coordinates=True)
    transport = msm.convert(
        [topology, states, Structures(coordinates=positions.copy())]
    )
    data, ids = atom_records(transport)
    assert ids == ['A', 'B'] and len(indices) == 3920
    assert np.array_equal(
        msm.pyunitwizard.get_value(positions, to_unit='nm'), xyz[:, indices]
    )
    assert np.array_equal(
        msm.pyunitwizard.get_value(
            msm.get(original, element='atom', coordinates=True), to_unit='nm'
        ),
        xyz,
    )
    assert (
        sha256(data).hexdigest()
        == '07ef43e0b5045973caa7f10b7007e6faa7c0a83fc86916056e960043b289fd23'
    )
    assert np.array_equal(
        fields, msm.get(original, element='atom', occupancy=True), equal_nan=True
    )
    assert sha256(model.read_bytes()).hexdigest() == checksum
    print(
        len(indices),
        'transported atoms,',
        int(missing),
        'missing heavy-atom occupancies,',
        int(np.isnan(fields).sum()),
        'original missing occupancies',
    )


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('raw', 'model', 'output'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    main(args.raw, args.model, args.output)
