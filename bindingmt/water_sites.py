"""Interpret generated AD4 W sites with the reviewed AutoDock dry.py."""

import base64
import hashlib
import os
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

import molsysmt as msm
import numpy as np
import pyunitwizard as puw
from argdigest import arg_digest
from depdigest import dep_digest
from pyunitwizard.record import QuantityRecord

from bindingmt._private.interface_records import _digest, _require
from bindingmt._private.serialization import json_copy
from bindingmt._private.smonitor import (
    ArgumentError,
    LibraryNotFoundError,
    WaterSiteOutputError,
    signal,
)
from bindingmt._version import __version__
from bindingmt.core.audit import audit_result
from bindingmt.core.results import DockingResult
from bindingmt.engines._vina_ad4 import _identity, _physical_ligand, _sha256, read_poses

_DRY_SHA256 = 'ed6b77ab827aacbe7b8424f26ff1adfc5cd7b6a4dec1ad700827ec9e6b2e5a7c'
_COMMAND = (
    '-I',
    '-B',
    'dry.py',
    '-d',
    '-F',
    '-r',
    'receptor.pdbqt',
    '-m',
    'W.map',
    '-i',
    'poses.pdbqt',
)


def _checked_inputs(result):
    record = result.to_dict()
    _require(
        audit_result(record)['status'] == 'consistent',
        'result',
        'Use a consistent result with capture_backend_inputs=True.',
    )
    provenance = record['provenance']
    ad4 = provenance.get('backend_output', {}).get('autodock4')
    _require(
        ad4 and ad4['maps']['hydrated'] is True and ad4['raw_pdbqt'],
        'result',
        'Use a hydrated AD4 docking result.',
    )
    artifacts = provenance['backend_artifacts']
    receptor = base64.b64decode(artifacts['receptor']['content_base64'])
    names = msm.get('pdbqt_text:' + receptor.decode(), element='group', group_name=True)
    _require(
        names is not None
        and len(names)
        and all(names)
        and not any(msm.element.group.water.is_water(name.upper()) for name in names),
        'result',
        'Use a receptor with named groups and no recognized fixed waters.',
    )
    # Repeat the adapter checks against the captured ligand, including the
    # complete row and branch maps. A receipt digest alone cannot check them.
    ligand = base64.b64decode(artifacts['partner']['content_base64'])
    physical, incoming = _physical_ligand(ligand, True)
    fresh = {'input_projection': incoming}
    xyz, _ = read_poses(
        {'physical_identity': _identity(physical), 'autodock4': fresh},
        ad4['raw_pdbqt'],
    )
    _require(
        incoming == ad4['input_projection']
        and fresh['output_projection'] == ad4['output_projection']
        and len(xyz) == len(result),
        'result',
        'Generated sites disagree with the captured raw poses.',
    )
    return ad4, receptor, xyz, physical


def _models(result, ad4, xyz):
    # The pinned script treats a PDBQT file as one ligand even with multiple
    # MODELs. Pass exact, separate Vina envelopes to isolate overlap tests.
    raw = ad4['raw_pdbqt']
    by_id = {pose.pose_id: pose for pose in result}
    maps_digest = _digest(ad4['maps'])
    for model, coordinates in zip(ad4['output_projection']['poses'], xyz, strict=True):
        label = model['model_id']
        pose = by_id.get('pose_' + label)
        block, end, raw = raw.partition('ENDMDL\n')
        _require(
            end
            and block.startswith(f'MODEL {label}\n')
            and pose is not None
            and pose.score_definitions['ad4']['context']['ad4_maps_sha256']
            == maps_digest,
            'result',
            'Model, pose identity or AD4 inventory mismatch.',
        )
        stored = puw.get_value(pose.coordinates, to_unit='angstrom')
        _require(
            np.shape(stored) == coordinates.shape
            and np.allclose(stored, coordinates, rtol=0, atol=1e-10),
            'result',
            'Physical pose coordinates disagree with the raw model.',
        )
        yield pose, model, (block + end).encode()
    _require(not raw, 'result', 'Unexpected content after the last Vina model.')


def _check(ok, reason):
    if not ok:
        raise WaterSiteOutputError(reason=reason)


def _removed(folder, sites):
    removed = {}
    for role, stride in [('lig', 1), ('rec', 2)]:
        lines = (folder / f'DEBUG_{role}_overlap.pdb').read_text().splitlines()
        _check(
            lines[:1] == ['MODEL']
            and lines[-1:] == ['ENDMDL']
            and (len(lines) - 2) % stride == 0,
            'Invalid overlap trace.',
        )
        # Receptor traces pair each removed row with a receptor atom.
        for line in lines[1:-1:stride]:
            _check(line in sites and line not in removed, 'Ambiguous overlap row.')
            removed[line] = 'ligand_overlap' if role == 'lig' else 'receptor_overlap'
    return removed


def _grid_decision(line):
    match = re.search(
        r'\[ Water\s+(STRONG|WEAK|DISPLC)\s+\( (-?\d+\.\d\d) \) .*?\]$', line
    )
    _check(match, 'Malformed map decision.')
    label, printed = match.groups()
    best = re.search(r'in getpoints, best: (-?\d+\.\d\d)\s+', line)
    # dry.py prints DISPLC even for False outside the map and for its
    # untouched initial minimum. Neither establishes a sampled affinity.
    if not best or printed == '999.00':
        _check(
            label == 'DISPLC'
            and ((not best and printed == '0.00') or (best and best[1] == printed)),
            'Contradictory missing map sample.',
        )
        return (
            label,
            'unresolved',
            'outside_map' if not best else 'no_grid_sample',
            None,
        )
    _check(best[1] == printed, 'Map score disagrees with the decision.')
    affinity = QuantityRecord.from_quantity(
        puw.quantity(float(printed), 'kcal/mol'),
        field='bindingmt.autodock4.water_affinity',
    ).to_dict()
    status = 'displaced' if label == 'DISPLC' else 'retained'
    return label, status, 'water_map', affinity


def _overlap_eligible(site):
    # This dry.py uses the alphabetic atom NAME for overlaps but the
    # final AutoDock TYPE for scoring. WAT misses the former.
    return ''.join(c for c in site['atom_name'] if c.isalpha()) == 'W'


def _decisions(folder, stdout, sites):
    rows = {s['pdbqt_line']: s for s in sites}
    _check(len(rows) == len(sites), 'Repeated water row within a pose.')
    removed = _removed(folder, rows)
    remaining = len(rows) - len(removed)
    lines = [line for line in stdout.splitlines() if line.startswith('Grid range:')]
    _check(
        len(lines) == remaining
        and f'[ filtered pose contains {remaining} waters ]' in stdout,
        'Missing or extra water map decisions.',
    )
    decisions = iter(map(_grid_decision, lines))
    retained = {'STRONG': [], 'WEAK': []}
    result = []
    for line, site in rows.items():
        eligible = _overlap_eligible(site)
        if line in removed:
            _check(eligible, 'Unexpected overlap for a skipped atom name.')
            label, status, reason, affinity = None, 'unresolved', removed[line], None
        else:
            label, status, reason, affinity = next(decisions)
            if status == 'retained':
                retained[label].append(line.strip())
        result.append(
            {
                **site,
                'overlap_name_eligible': eligible,
                'status': status,
                'reason': reason,
                'provider_label': label,
                'map_affinity': affinity,
            }
        )
    for label, expected in retained.items():
        echoed = (folder / f'poses_ADT_{label}.pdb').read_text().splitlines()
        _check(echoed == expected, 'Retained rows disagree with map decisions.')
    return result


def _run(folder, block, model, timeout_seconds):
    (folder / 'poses.pdbqt').write_bytes(block)
    completed = subprocess.run(
        [sys.executable, *_COMMAND],
        cwd=folder,
        capture_output=True,
        stdin=subprocess.DEVNULL,
        check=True,
        timeout=timeout_seconds,
    )
    try:
        output = (folder / 'poses_DRY_SCORED.pdbqt').read_bytes()
        _check(
            output.startswith(b'MODEL ' + model['model_id'].encode() + b'\n')
            and output.rstrip().endswith(b'ENDMDL'),
            'Missing scored model.',
        )
        sites = _decisions(folder, completed.stdout.decode(), model['sites'])
        remarks = re.findall(r'^REMARK +(\w+) +water \( score: ', output.decode(), re.M)
        _check(
            remarks
            == [s['provider_label'] for s in sites if s['status'] == 'retained'],
            'Scored model disagrees with retained labels.',
        )
    except (FileNotFoundError, UnicodeDecodeError) as error:
        raise WaterSiteOutputError(
            reason='Missing or invalid dry.py output.'
        ) from error
    return sites, output, completed


@dep_digest('recorda')
def _recording_provider():
    import recorda

    return recorda


def _source_pins(result):
    """Only declared digests. The classifier verifies these during execution."""
    pins = dict(expected_script_sha256=_DRY_SHA256)
    try:
        ad4 = result.provenance['backend_output']['autodock4']
        maps = ad4['maps']
        for name, value in [
            ('capture', ad4['content_sha256']),
            ('raw', ad4['raw_sha256']),
            ('map', maps['sha256'][maps['map_prefix'] + '.W.map']),
        ]:
            if isinstance(value, str) and re.fullmatch('[0-9a-f]{64}', value):
                pins['declared_' + name + '_sha256'] = value
    except (AttributeError, KeyError, TypeError):
        pass  # Native validation owns malformed inputs.
    return pins


def _decision(report):
    return dict(
        models=len(report['poses']),
        sites=sum(report['counts'].values()),
        counts=report['counts'],
        reasons=dict(
            Counter(s['reason'] for pose in report['poses'] for s in pose['sites'])
        ),
        site_axis='raw_model_and_serial',
        length_unit=report['coordinate_unit'],
        evidence_verified=True,
        report_sha256=_digest(report),
        omitted=['poses', 'coordinates', 'files', 'streams'],
    )


@signal(tags=['api', 'analysis', 'docking'])
@arg_digest(config='bindingmt._argdigest')
def classify_water_sites(
    result: DockingResult,
    *,
    dry_script: str | Path,
    water_map: str | Path,
    timeout_seconds: int = 60,
    return_recorda: bool = False,
) -> dict | tuple:
    """Run the reviewed AutoDock dry.py on each captured hydrated AD4 pose.

    Supply a live or reopened DockingResult with captured PDBQT inputs, the
    reviewed upstream script and the W map used by the search. Each pose
    runs in isolation under the current Python interpreter with the specified
    timeout in seconds. Vina is not run. Receptors with MolSysMT-recognized
    water names are refused to avoid double counting.

    The detached JSON report follows raw MODEL order, retaining the current
    pose ID and rank. Each generated row carries its original serial,
    zero-based input row, branch, coordinates in nm, provider label, status
    and reason. Map affinities are provider values printed to two decimals
    in kcal/mol. Overlap removals and absent grid samples are unresolved.
    These labels describe the upstream filter, not observed occupancy.

    Invalid inputs raise ArgumentError. File, provider and subprocess
    failures propagate. Missing or contradictory successful output raises
    WaterSiteOutputError. The source result, coordinates and scores are unchanged.

    With return_recorda=True, return (report, operation_record) from the
    optional Recorda provider. An existing session owns capture policy and
    finalization. Otherwise the explicit request creates a private journal.
    The binding decision records bounded counts and a digest, omitting poses.
    """
    provider = _recording_provider() if return_recorda else sys.modules.get('recorda')
    boundary = getattr(provider, 'call', None)
    if not callable(boundary):
        if return_recorda:
            raise LibraryNotFoundError(
                library='recorda',
                message='Water classification requires recorda.call for an explicit record.',
            )
        return _classify(result, dry_script, water_map, timeout_seconds)
    with boundary(
        'bindingmt.classify_water_sites',
        profile='water_site_classification',
        return_recorda=return_recorda,
        inputs=_source_pins(result),
        parameters=dict(
            method='AutoDock dry.py',
            timeout_seconds_per_pose=timeout_seconds,
            receptor_water_policy='reject_molsysmt_water_names',
        ),
        implementation=dict(package='bindingmt', version=__version__),
    ) as call:
        try:
            report = _classify(result, dry_script, water_map, timeout_seconds)
        except Exception as exc:
            if call.captures_outputs:
                try:
                    rejection = dict(error_type=type(exc).__name__)
                    if isinstance(exc, ArgumentError):
                        rejection['argument'] = exc.extra.get('arg_name')
                    call.output('rejection', rejection, structured=True)
                except Exception:
                    exc.add_note(
                        'Recorda could not store the classification rejection.'
                    )
            raise
        if call.captures_outputs:
            call.output('decision', _decision(report), structured=True)
    return call.result(report)


def _classify(result, dry_script, water_map, timeout_seconds):
    ad4, receptor, xyz, _ = _checked_inputs(result)
    try:
        models = list(_models(result, ad4, xyz))
        maps = ad4['maps']
        expected = maps['sha256'][maps['map_prefix'] + '.W.map']
    except (KeyError, IndexError, AttributeError, TypeError, ValueError) as error:
        raise ArgumentError(
            arg_name='result', reason='Malformed hydrated evidence.'
        ) from error

    script = dry_script.read_bytes()
    _require(
        _sha256(script) == _DRY_SHA256,
        'dry_script',
        'Use the reviewed AutoDock dry.py.',
    )
    grid = water_map.read_bytes()
    _require(
        _sha256(grid) == expected,
        'water_map',
        'W map differs from the docking inventory.',
    )
    poses = []
    counts = Counter()
    scored = hashlib.sha256()
    with TemporaryDirectory(prefix='bindingmt-dry-') as tmp:
        for i, (pose, model, block) in enumerate(models):
            folder = Path(tmp) / str(i)
            folder.mkdir()
            (folder / 'dry.py').write_bytes(script)
            (folder / 'receptor.pdbqt').write_bytes(receptor)
            (folder / 'W.map').write_bytes(grid)
            sites, output, run = _run(folder, block, model, timeout_seconds)
            counts.update(s['status'] for s in sites)
            scored.update(output)
            poses.append(
                {
                    'pose_id': pose.pose_id,
                    'rank': pose.rank,
                    'model_id': model['model_id'],
                    'receptor_state_id': pose.receptor_state_id,
                    'partner_state_id': pose.partner_state_id,
                    'input_sha256': _sha256(block),
                    'scored_sha256': _sha256(output),
                    'stdout_sha256': _sha256(run.stdout),
                    # Python includes the random absolute path in SyntaxWarnings.
                    'normalized_stderr_sha256': _sha256(
                        run.stderr.replace(os.fsencode(folder), b'<scratch>')
                    ),
                    'syntax_warnings': run.stderr.count(b'SyntaxWarning:'),
                    'sites': sites,
                }
            )
    return json_copy(
        {
            'schema_version': '1.0',
            'scope': 'autodock4_water_sites',
            'method': 'AutoDock dry.py',
            'script_sha256': _DRY_SHA256,
            'python_version': sys.version.split()[0],
            'arguments': list(_COMMAND),
            'timeout_seconds_per_pose': timeout_seconds,
            'receptor_water_policy': 'reject_molsysmt_water_names',
            'receptor_sha256': _sha256(receptor),
            'water_map_sha256': expected,
            'ad4_sha256': ad4['content_sha256'],
            'raw_sha256': ad4['raw_sha256'],
            'scored_sha256': scored.hexdigest(),
            'coordinate_unit': ad4['output_projection']['coordinate_unit'],
            'counts': {s: counts[s] for s in ('retained', 'displaced', 'unresolved')},
            'poses': poses,
        },
        'water_sites',
    )
