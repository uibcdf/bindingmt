"""Replay the unresolved TIMs template assignments using pinned local inputs."""

import argparse
import json
from hashlib import sha256
from pathlib import Path
from tarfile import open as open_tar
from tempfile import TemporaryDirectory

import molsysmt as msm
import numpy as np

import bindingmt as bmt

_MONOMER_SHA = '5f33a9bc769eed6f07d4e775431d714137fbc7f5a0d1bfcf1609c79683d66c41'
_ARCHIVE_SHA = 'b7ef8f33bc3a5c20d3fba4188c06c4cfad5f066bdc6cf88386fe019ea696b0d4'
_TEMPLATES = (
    (
        '1TPD',
        'P04789.h5msm',
        '1840874b24c1c5d7c43f374b35a3a3e50d1b551e3e88a6dedddf1bdf1b1cd8a8',
        116,
        729,
    ),
    (
        '2JK2',
        'P60174.h5msm',
        '8ebf59b81abbe82c93f88d52401a5ce0edd8729de679ae238a1ef4fd1fa66d6e',
        141,
        21415919616,
    ),
)


def _verify(data, expected, label):
    if sha256(data).hexdigest() != expected:
        raise ValueError(f'Unexpected SHA-256 for {label}.')


def _heavy(path):
    system = msm.convert(str(path), to_form='molsysmt.MolSys')
    return msm.extract(system, selection='atom_type != "H"')


def _coordinates(system):
    return np.asarray(
        bmt.pyunitwizard.get_value(msm.get(system, coordinates=True), to_unit='nm')
    )[0]


def _receive(monomer, template, template_id, historical_pairs, optimal_count):
    before = _coordinates(monomer).copy()
    assignments = []
    for chain_ids in (['A', 'B'], ['B', 'A']):
        candidate, report = bmt.model_complex_from_template(
            [monomer, monomer],
            template,
            chain_ids,
            hypothesis_id=f'{template_id}-{chain_ids[0]}',
            return_report=True,
        )
        if candidate is not None or report['status'] != 'indeterminate':
            raise ValueError(
                f'{template_id} returned an unexpected placement status: {report["status"]}.'
            )
        reason = report['reason']
        alignment = report['placements'][0]['fit']['alignment']
        if (
            reason
            != {
                'code': 'alignment_conflicting',
                'stage': 'alignment',
                'partner_index': 0,
            }
            or alignment['stop_reason'] != 'distinct_region_maps'
            or alignment['optimal_alignment_count'] != optimal_count
        ):
            raise ValueError(f'{template_id} returned unexpected ambiguity evidence.')
        assignments.append(
            {
                'template_chain_ids': chain_ids,
                'status': report['status'],
                'reason': reason,
                'stop_reason': alignment['stop_reason'],
                'optimal_alignment_count': alignment['optimal_alignment_count'],
                'examined_alignments': alignment['examined_alignments'],
            }
        )
    np.testing.assert_array_equal(_coordinates(monomer), before)
    return {
        'template': template_id,
        'historical_contact_pairs_at_0.5_nm': historical_pairs,
        'assignments': assignments,
    }


def _recover_template_geometry(template):
    chain_ids = ['A', 'B']
    shift_nm = [1.0, -0.5, 0.25]
    shift = bmt.pyunitwizard.quantity(np.array([[shift_nm]]), 'nm')
    labels = list(msm.get(template, element='chain', chain_id=True))
    selections = [
        msm.select(template, f'chain_index == {labels.index(chain)}')
        for chain in chain_ids
    ]
    partners = [
        msm.structure.translate(
            msm.extract(template, selection=indices), translation=shift
        )
        for indices in selections
    ]
    candidate, report = bmt.model_complex_from_template(
        partners,
        template,
        chain_ids,
        hypothesis_id='2JK2-translated-chain-recovery',
        return_report=True,
    )
    if report['status'] != 'placed':
        raise ValueError(f'2JK2 geometry control refused the fit: {report["reason"]}.')
    max_errors = []
    template_coordinates = _coordinates(template)
    output_coordinates = _coordinates(candidate)
    for row, indices in zip(report['placements'], selections, strict=True):
        source, output = np.asarray(row['maps']['atom']).T
        np.testing.assert_array_equal(source, np.arange(len(indices)))
        expected = template_coordinates[indices]
        actual = output_coordinates[output]
        np.testing.assert_allclose(actual, expected, rtol=0, atol=1e-7)
        max_errors.append(float(np.max(np.abs(actual - expected))))
    return {
        'template': '2JK2',
        'hypothesis_id': report['hypothesis_id'],
        'status': report['status'],
        'template_chain_ids': chain_ids,
        'input_shift_nm': shift_nm,
        'mapped_atoms_by_chain': [len(indices) for indices in selections],
        'max_coordinate_component_error_nm': max(max_errors),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('monomer_modelcif', type=Path)
    parser.add_argument('tims_archive', type=Path)
    args = parser.parse_args()
    _verify(args.monomer_modelcif.read_bytes(), _MONOMER_SHA, args.monomer_modelcif)
    _verify(args.tims_archive.read_bytes(), _ARCHIVE_SHA, args.tims_archive)
    monomer = _heavy(args.monomer_modelcif)
    cases = []
    geometry_control = None
    with (
        TemporaryDirectory(prefix='bindingmt-tims-') as directory,
        open_tar(args.tims_archive) as archive,
    ):
        for template_id, name, digest, historical_pairs, optimal_count in _TEMPLATES:
            with archive.extractfile(f'panel/originales/{name}') as stream:
                data = stream.read()
            _verify(data, digest, name)
            path = Path(directory) / name
            path.write_bytes(data)
            template = _heavy(path)
            cases.append(
                _receive(
                    monomer, template, template_id, historical_pairs, optimal_count
                )
            )
            if template_id == '2JK2':
                geometry_control = _recover_template_geometry(template)
    print(
        json.dumps(
            {
                'monomer_sha256': _MONOMER_SHA,
                'archive_sha256': _ARCHIVE_SHA,
                'molsysmt_version': msm.__version__,
                'cases': cases,
                'geometry_control': geometry_control,
            },
            indent=2,
            allow_nan=False,
        )
    )


if __name__ == '__main__':
    main()
