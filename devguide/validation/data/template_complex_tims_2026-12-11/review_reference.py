"""Replay TcTIM against withheld 1TCD and export the same inputs for DockQ."""

import argparse
import json
from pathlib import Path

import molsysmt as msm
import numpy as np
from replay import _MONOMER_SHA, _coordinates, _heavy, _verify
from replay_invariant import _TEMPLATES

import bindingmt as bmt

_ROLES = dict(A='chain_index==0', B='chain_index==1')
_NON_TIM = 'd8f23749da9ec22da2e17bb31c33803e3db6123233cd0404bdc005111196e7a3'


def _maps(model, reference, exchange):
    assignments = {}
    for name, order in [('fixed', 'AB'), ('swapped', 'BA')]:
        if not exchange and name == 'swapped':
            continue
        pairs = []
        for source, target in zip('AB', order, strict=True):
            r = msm.topology.get_invariant_sequence_pairs(
                model,
                reference,
                selection=_ROLES[source],
                reference_selection=_ROLES[target],
            )
            assert r['status'] == 'evaluated' and set(r['pair_status']) == {'identical'}
            assert len(r['identical_group_pairs']) == len(
                r['selected_reference_indices']
            )
            pairs.extend(r['identical_group_pairs'])
        assignments[name] = dict(
            group_pairs=pairs,
            provenance='molsysmt.topology.get_invariant_sequence_pairs on complete chains',
        )
    return assignments


def _measure(model, reference, case, source_id, reference_id, output):
    path = output / case
    path.mkdir()
    carrier = path / 'model.h5msm'
    msm.h5msm.write(model, str(carrier), format_version='1.0')
    restored = msm.h5msm.read(str(carrier))
    np.testing.assert_array_equal(_coordinates(restored), _coordinates(model))
    model = restored
    assignments = _maps(model, reference, case == 'tctim')
    result = bmt.assess_interface_against_reference(
        model,
        reference,
        participants=_ROLES,
        reference_participants=_ROLES,
        source_id=source_id,
        reference_id=reference_id,
        assignments=assignments,
        max_dense_pairs=4_400_000,
    )
    print(case, result['status'], len(result['model']['contact_pairs']), flush=True)
    assert result['status'] == 'evaluated'
    (path / 'result.json').write_text(
        json.dumps(result, allow_nan=False, indent=2) + '\n'
    )
    for name, system in [('model', model), ('reference', reference)]:
        # The PDB writer requires finite metadata even for rebuilt atoms.
        export = msm.copy(system)
        # file:pdb writes chain_name. Placement distinguishes copies by chain_id.
        ids = list(msm.get(export, element='chain', chain_id=True))
        assert ids == ['A', 'B']
        msm.set(export, element='chain', chain_name=ids)
        shape = (1, msm.get(export, n_atoms=True))
        msm.set(
            export,
            element='atom',
            occupancy=np.ones(shape),
            b_factor=bmt.pyunitwizard.quantity(np.zeros(shape), 'angstrom**2'),
        )
        destination = path / f'{name}.pdb'
        msm.convert(export, to_form=str(destination))
        restored = _heavy(destination)
        assert list(msm.get(restored, element='chain', chain_id=True)) == ids
        for attribute in ('chain_index', 'group_index', 'atom_name', 'group_name'):
            np.testing.assert_array_equal(
                msm.get(restored, element='atom', **{attribute: True}),
                msm.get(system, element='atom', **{attribute: True}),
            )
        np.testing.assert_allclose(
            _coordinates(restored), _coordinates(system), atol=5.1e-5, rtol=0
        )
    for name, row in result['assignments'].items():
        print(
            name,
            row['fnat']['numerator'],
            row['fnat']['denominator'],
            row['interface_rmsd']['rmsd_nm'],
            [r['rmsd_nm'] for r in row['partner_rmsd'].values()],
            flush=True,
        )
    return result


def verify(output):
    for case, counts in [('tctim', (104, 116, 116)), ('1ycr', (39, 48, 46))]:
        path = output / case
        result = json.loads((path / 'result.json').read_text())
        upstream = json.loads((path / 'upstream.json').read_text())
        assert (
            upstream['dockq_version'] == '2.1.3'
            and upstream['length_unit'] == 'angstrom'
        )
        for name in ('model.pdb', 'reference.pdb'):
            _verify((path / name).read_bytes(), upstream['input_sha256'][name], name)
        expected = {'fixed', 'swapped'} if case == 'tctim' else {'fixed'}
        assert set(result['assignments']) == set(upstream['assignments']) == expected
        assert (
            result['status'] == 'evaluated'
            and result['method']['distance_unit'] == 'nm'
        )
        for name, row in result['assignments'].items():
            other = upstream['assignments'][name]
            assert other['chain_map'] == {
                v: k for k, v in row['model_to_reference_roles'].items()
            }
            f = row['fnat']
            assert (
                f['numerator'],
                f['denominator'],
                len(result['model']['contact_pairs']),
            ) == counts
            assert (
                other['nat_correct'],
                other['nat_total'],
                other['model_total'],
            ) == counts
            assert f['value'] == other['fnat']
            direction = (
                'B_after_fit_A' if other['class1'] == 'receptor' else 'A_after_fit_B'
            )
            observed = [
                row['interface_rmsd']['rmsd_nm'],
                row['partner_rmsd'][direction]['rmsd_nm'],
            ]
            lengths = bmt.pyunitwizard.quantity(
                np.array([other['iRMSD'], other['LRMSD']]), upstream['length_unit']
            )
            target = bmt.pyunitwizard.get_value(lengths, to_unit='nm')
            np.testing.assert_allclose(observed, target, rtol=0, atol=1e-5)
            print(
                case,
                name,
                direction,
                'absolute differences in nm',
                abs(observed - target),
            )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    inputs = parser.add_argument_group('inputs for generating a fresh replay')
    inputs.add_argument('--monomer', type=Path)
    inputs.add_argument('--shared', type=Path)
    args = parser.parse_args()
    if not args.monomer and not args.shared:
        verify(args.output)
        return
    if not args.monomer or not args.shared:
        parser.error('Supply both --monomer and --shared to generate inputs.')
    args.output.mkdir(parents=True, exist_ok=True)
    _verify(args.monomer.read_bytes(), _MONOMER_SHA, args.monomer)
    mono = _heavy(args.monomer)

    def original(key):
        _, filename, digest = next(row for row in _TEMPLATES if row[0] == key)
        path = args.shared / filename
        _verify(path.read_bytes(), digest, path)
        return _heavy(path)

    model, report = bmt.model_complex_from_template(
        [mono, mono],
        original('1TPD'),
        ['A', 'B'],
        anchor_policy='invariant',
        hypothesis_id='P52270-1TPD',
        return_report=True,
    )
    assert report['status'] == 'placed'
    _measure(
        model, original('1TCD'), 'tctim', 'AF-P52270-F1-v6-on-1TPD', '1TCD', args.output
    )
    (args.output / 'tctim' / 'placement.json').write_text(
        json.dumps(report, allow_nan=False, indent=2) + '\n'
    )
    path = Path(msm.__file__).parent / 'data/pdb/1ycr.pdb'
    _verify(path.read_bytes(), _NON_TIM, path)
    reference = _heavy(path)
    model = msm.structure.translate(
        reference,
        selection=_ROLES['B'],
        translation=bmt.pyunitwizard.quantity(np.array([[[0.1, -0.2, 0.0]]]), 'nm'),
    )
    _measure(model, reference, '1ycr', '1YCR-B-translated', '1YCR', args.output)


if __name__ == '__main__':
    main()
