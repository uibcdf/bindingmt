"""Replay the six Praxis template assignments with both anchor policies."""

import argparse
import json
from pathlib import Path

import molsysmt as msm
import numpy as np
from replay import _ARCHIVE_SHA, _coordinates, _heavy, _verify

import bindingmt as bmt

_MODELS = {
    'E0SA87': '0d50717983c0d99f7e9e38b8823547301b4c3cdb84e1e680f98c925470021ac6',
    'A0A1I7VC25': '9107913673c964e5ee447394d9aeac35110dfd807eb8a11b6bded6b066423997',
}
_TEMPLATES = (
    (
        '1TPD',
        'P04789.h5msm',
        '1840874b24c1c5d7c43f374b35a3a3e50d1b551e3e88a6dedddf1bdf1b1cd8a8',
    ),
    (
        '1TCD',
        'P52270.h5msm',
        '40af13f83cd32034e99d52219513ae8def863a03fc7e82621c3d9edba79be9dd',
    ),
    (
        '2JK2',
        'P60174.h5msm',
        '8ebf59b81abbe82c93f88d52401a5ce0edd8729de679ae238a1ef4fd1fa66d6e',
    ),
)
_STRICT_OPTIMA = {
    'E0SA87': (7_219_445_760, 82_915_522_560, 16_957_440),
    'A0A1I7VC25': (233_280, 1_714_176, 13_608),
}


def _copy_receipt(row, original, output, template_coordinates):
    evidence = row['anchor_evidence']
    fit = row['fit']
    assert evidence['proof']['status'] == 'evaluated'
    assert evidence['requested_atom_pairs'] == fit['atom_correspondence']
    source, candidate = np.asarray(row['maps']['atom']).T
    np.testing.assert_array_equal(source, np.arange(len(original)))
    (transform,) = fit['transforms']
    assert transform['length_unit'] == 'nm'
    center = np.asarray(transform['rotation_center'])
    rotation = np.asarray(transform['rotation'])
    np.testing.assert_allclose(np.linalg.det(rotation), 1.0, rtol=0, atol=1e-12)
    predicted = (original - center) @ rotation.T + center + transform['translation']
    np.testing.assert_allclose(output[candidate], predicted, rtol=0, atol=1e-6)
    fit_source, fit_target = np.asarray(fit['atom_correspondence']).T
    delta = predicted[fit_source] - template_coordinates[fit_target]
    measured_rmsd = np.sqrt(np.mean(np.sum(delta**2, axis=1)))
    np.testing.assert_allclose(measured_rmsd, transform['rmsd'], rtol=0, atol=1e-6)
    return {
        'copy_id': row['copy_id'],
        'template_chain_id': row['template_chain_id'],
        'template_chain_index': row['template_chain_index'],
        'output_chain_id': row['output_chain_id'],
        'output_chain_index': row['output_chain_index'],
        'mapped_atoms': len(source),
        'coverage': evidence['coverage'],
        'proof_counts': evidence['proof']['counts'],
        'fit_rmsd_nm': transform['rmsd'],
        'max_replay_component_error_nm': float(
            np.max(np.abs(output[candidate] - predicted))
        ),
    }


def _run_case(model, monomer, template_id, template, expected_optima):
    original = _coordinates(monomer).copy()
    template_coordinates = _coordinates(template).copy()
    args = ([monomer, monomer], template, ['A', 'B'])
    strict, strict_report = bmt.model_complex_from_template(
        *args, hypothesis_id=f'{model}-{template_id}-strict', return_report=True
    )
    assert strict is None and strict_report['schema_version'] == '0.1'
    assert strict_report['status'] == 'indeterminate'
    assert strict_report['reason']['code'] == 'alignment_conflicting'
    alignment = strict_report['placements'][0]['fit']['alignment']
    assert alignment['optimal_alignment_count'] == expected_optima

    hypothesis = f'{model}-{template_id}-invariant'
    candidate, report = bmt.model_complex_from_template(
        *args, anchor_policy='invariant', hypothesis_id=hypothesis, return_report=True
    )
    assert report['schema_version'] == '0.2' and report['hypothesis_id'] == hypothesis
    assert json.loads(json.dumps(report, allow_nan=False)) == report
    np.testing.assert_array_equal(_coordinates(monomer), original)
    np.testing.assert_array_equal(_coordinates(template), template_coordinates)
    placements = report['placements']
    assert [row['template_chain_id'] for row in placements] == ['A', 'B']
    if report['status'] == 'placed':
        assert list(msm.get(candidate, element='chain', chain_id=True)) == ['A', 'B']
        output = _coordinates(candidate)
        assert len(output) == 2 * len(original)
        copies = [
            _copy_receipt(row, original, output, template_coordinates)
            for row in placements
        ]
    else:
        assert candidate is None
        copies = [
            {
                'copy_id': row['copy_id'],
                'template_chain_id': row['template_chain_id'],
                'anchor_evidence': row['anchor_evidence'],
            }
            for row in placements
        ]
    return {
        'monomer': model,
        'template': template_id,
        'strict': {
            'status': strict_report['status'],
            'reason': strict_report['reason'],
            'optimal_alignment_count': expected_optima,
        },
        'invariant': {
            'status': report['status'],
            'reason': report['reason'],
            'copies': copies,
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input_directory', type=Path)
    args = parser.parse_args()
    monomers = {}
    for accession, digest in _MODELS.items():
        path = args.input_directory / f'{accession}.cif'
        _verify(path.read_bytes(), digest, path)
        monomers[accession] = _heavy(path)
    cases = []
    for index, (pdb_id, name, digest) in enumerate(_TEMPLATES):
        path = args.input_directory / name
        _verify(path.read_bytes(), digest, path)
        template = _heavy(path)
        for accession, monomer in monomers.items():
            cases.append(
                _run_case(
                    accession,
                    monomer,
                    pdb_id,
                    template,
                    _STRICT_OPTIMA[accession][index],
                )
            )
    print(
        json.dumps(
            {
                'molsysmt_version': msm.__version__,
                'monomer_sha256': _MODELS,
                'source_template_archive_sha256': _ARCHIVE_SHA,
                'template_sha256': {pdb_id: digest for pdb_id, _, digest in _TEMPLATES},
                'cases': cases,
            },
            indent=2,
            allow_nan=False,
        )
    )


if __name__ == '__main__':
    main()
