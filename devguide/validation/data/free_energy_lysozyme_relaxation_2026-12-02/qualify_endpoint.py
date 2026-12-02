"""Qualify BindingMT's public live calculation on the archived AMBER control."""

import argparse
import json
from copy import deepcopy
from hashlib import file_digest, sha256
from pathlib import Path
from unittest.mock import patch

import molsysmt as msm

from bindingmt.exceptions import ArgumentError, MMGBSAInheritanceError
from bindingmt.free_energy import MMGBSAResult, estimate_mm_gbsa

TERMS = ('mm', 'gbsa', 'total')


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    with path.open('rb') as stream:
        return file_digest(stream, 'sha256').hexdigest()


def qualify(base, series, output):
    carrier = series / 'series.h5msm'
    archived = MMGBSAResult.read(series / 'endpoint.json', experimental=True).to_dict()
    reference = read(series / 'reference-frames.json')
    preparation = read(series / 'preparation.json')
    topologies = {role: base / f'{role}.prmtop' for role in preparation['atom_maps']}
    order = [3, 0, 2, 1]
    arguments = {
        'topologies': topologies,
        'preparation': preparation,
        'structure_indices': order,
        'population': archived['population'],
        'experimental': True,
    }
    record = estimate_mm_gbsa(carrier, **arguments)
    result = record.to_dict()
    assert result['origin'] == 'evaluated_amber'
    assert result['structure_indices'] == order == archived['structure_indices']
    assert result['preparation_sha256'] == archived['preparation_sha256']
    assert [row['structure_index'] for row in reference['structures']] == order
    reference_error = max(
        abs(frame['systems'][role][term] - control['roles'][role][term])
        for frame, control in zip(
            result['frames'], reference['structures'], strict=True
        )
        for role in topologies
        for term in TERMS
    )
    cuda_error = max(
        abs(frame['difference'][term] - control['difference'][term])
        for frame, control in zip(result['frames'], archived['frames'], strict=True)
        for term in TERMS
    )
    assert reference_error <= 1e-6 and cuda_error <= 0.01

    negative_reports = {}
    for role in ('receptor', 'ligand'):
        invalid_topology = base / 'negative' / f'{role}.prmtop'
        bad_preparation = deepcopy(preparation)
        bad_preparation['input_sha256'][role] = digest(invalid_topology)
        with patch.object(
            msm,
            'convert',
            side_effect=AssertionError('Context opened before admission'),
        ) as context:
            try:
                estimate_mm_gbsa(
                    carrier,
                    **{
                        **arguments,
                        'topologies': {**topologies, role: invalid_topology},
                        'preparation': bad_preparation,
                    },
                )
            except MMGBSAInheritanceError as exc:
                assert exc.role == role
                assert exc.report['inherited'] is False
                assert [change['kind'] for change in exc.report['differences']] == [
                    'improper',
                    'improper',
                ]
                negative_reports[role] = exc.report
            else:
                raise AssertionError(
                    f'Accepted the original mismatched {role} topology.'
                )
            context.assert_not_called()

    tampered = deepcopy(result)
    tampered['amber_evidence']['parameter_inheritance']['ligand']['inherited'] = False
    tampered.pop('content_sha256')
    tampered['content_sha256'] = sha256(
        json.dumps(
            tampered, sort_keys=True, separators=(',', ':'), allow_nan=False
        ).encode()
    ).hexdigest()
    try:
        MMGBSAResult(tampered, experimental=True)
    except ArgumentError:
        pass
    else:
        raise AssertionError('Accepted a rehashed negative inheritance report.')

    output.mkdir()
    endpoint = output / 'endpoint.json'
    record.save(endpoint)
    reopened = MMGBSAResult.read(endpoint, experimental=True)
    assert reopened.to_dict() == result
    reopened.verify_inputs(carrier, topologies=topologies)
    receipt = {
        'structure_indices': order,
        'chemical_state_index': preparation['chemical_state_index'],
        'endpoint_record_id': result['record_id'],
        'endpoint_sha256': digest(endpoint),
        'endpoint_totals_kJ_per_mol': [
            row['difference']['total'] for row in result['frames']
        ],
        'max_abs_reference_role_error_kJ_per_mol': reference_error,
        'max_abs_cuda_signed_error_kJ_per_mol': cuda_error,
        'negative_inheritance_reports': negative_reports,
        'negative_contexts_created': 0,
        'rehashed_failed_inheritance_rejected': True,
    }
    (output / 'comparison.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(
        json.dumps(
            {
                key: value
                for key, value in receipt.items()
                if key != 'negative_inheritance_reports'
            }
        )
    )


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('base', 'series', 'output'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    qualify(args.base, args.series, args.output)
