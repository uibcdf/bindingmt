"""Receive MolSysMT #831 on untouched 3K97 fragments, including the final bond."""

import json
import sys
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

import molsysmt as msm
import numpy as np
import pyunitwizard as puw
from panel import inventory

HERE = Path(__file__).resolve().parent


def read(file, data, **options):
    file.write_bytes(data)
    obj = msm.convert(str(file), to_form='molsysmt.MolSys', **options)
    assert file.read_bytes() == data
    ids = msm.get(obj, element='atom', atom_id=True)
    xyz = puw.get_value(msm.get(obj, coordinates=True), to_unit='nm')
    pairs = msm.get(obj, element='bond', bonded_atom_pairs=True, chemical_state=0)
    bonds = sorted(tuple(sorted((int(ids[i]), int(ids[j])))) for i, j in pairs)
    return list(ids), xyz, bonds


def compare(original, check):
    assert original[0] == check[0]
    np.testing.assert_array_equal(original[1], check[1])
    assert original[2] == check[2]


def receive(archive):
    selected, files = inventory(archive)
    baseline = json.loads((HERE / 'panel.json').read_bytes())
    assert selected['members'] == baseline['members']
    module = Path(msm.__file__).parent / 'native/pdb_file_handler.py'
    out = dict(reader_sha256=sha256(module.read_bytes()).hexdigest(), entries={})
    with TemporaryDirectory() as directory:
        root = Path(directory)
        for (suffix, data), size in zip(
            files.items(), baseline['3K97']['atoms'], strict=True
        ):
            original = read(root / 'original.pdb', data)
            assert len(original[0]) == size
            terminated = data if data.rstrip().endswith(b'END') else data + b'END\n'
            compare(original, read(root / 'control.pdb', terminated))
            row = dict(
                sha256=sha256(data).hexdigest(), atoms=size, bonds=len(original[2])
            )
            if suffix == '_4CD.native':
                literal = read(root / 'raw.pdb', data, get_missing_bonds=False)
                compare(
                    literal,
                    read(root / 'literal.pdb', terminated, get_missing_bonds=False),
                )
                for record in (literal, original):
                    assert (1694, 1700) in record[2]
                row.update(literal_bonds=len(literal[2]), last_pair=[1694, 1700])
            out['entries']['3K97_A' + suffix + '.pdb'] = row
    return out


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Keep checks enabled.')
    print(msm.__file__)
    result = receive(Path(sys.argv[1]))
    print(result)
    Path(sys.argv[2]).write_text(json.dumps(result, indent=2) + '\n')
