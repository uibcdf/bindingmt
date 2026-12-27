"""Opt-in local Foldseek-Interface execution for explicit protein dimers."""

import hashlib
import json
import os
import re
import shutil
import signal as process_signal
import subprocess
import tempfile
import time
from collections.abc import Mapping
from pathlib import Path

import numpy as np
from argdigest import arg_digest
from depdigest import dep_digest

from bindingmt._private.interface_records import _require
from bindingmt._private.smonitor import (
    ArgumentError,
    CapabilityMismatchError,
    FoldseekOutputError,
    signal,
)
from bindingmt.interface_search import (
    _EXTRACTION_SCHEMA,
    _HEADER,
    _MAX_BYTES,
    _VERSIONS,
    _inventory,
    read_foldseek_interface_search,
)

_SETTINGS = ('--threads', '1', '-v', '2')
_EVIDENCE = ('chains.lookup', 'dimers.lookup', 'interfaces.fasta')
_PROFILE = (
    *_SETTINGS,
    '--distance-threshold',
    '10',
    '--min-interface-residues-perchain',
    '4',
)


def _transport(system, role):
    """Write one selected conformation, retaining only primary heavy-atom sites."""
    import molsysmt as msm
    from molsysmt.native import MolSys, Structures

    _require(
        isinstance(system, MolSys) and msm.get(system, n_structures=True) == 1,
        role,
        'Supply a single-state MolSys for each occurrence.',
    )
    atoms = msm.select(system, selection='molecule_type=="protein" and atom_type!="H"')
    _require(0 < len(atoms) <= 99999, role, 'Supply 1 to 99999 protein heavy atoms.')
    indices = msm.get(system, element='atom', selection=atoms, chain_index=True)
    chains = list(dict.fromkeys(map(int, indices)))
    _require(len(chains) == 2, role, 'Supply exactly two protein chains.')
    heavy = msm.extract(system, selection=atoms)
    ids, names = msm.get(heavy, element='chain', chain_id=True, chain_name=True)
    ids = list(map(str, ids))
    _require(
        len(set(ids)) == len(ids) == 2
        and all(re.fullmatch('[A-Za-z0-9]', c) for c in ids),
        role,
        'Use distinct single-character alphanumeric chain IDs.',
    )
    xyz, occ, bf = msm.get(
        heavy, element='atom', coordinates=True, occupancy=True, b_factor=True
    )
    _require(
        xyz is not None
        and np.isfinite(msm.pyunitwizard.get_value(xyz, to_unit='nm')).all(),
        role,
        'Use finite coordinates on both chains.',
    )
    # MolSysMT's primary coordinates provide one site per atom even with
    # alternate locations. Never replace absent observations on the source.
    fields = {}
    if (
        occ is not None
        and bf is not None
        and np.isfinite(occ).all()
        and np.isfinite(msm.pyunitwizard.get_value(bf, to_unit='angstrom**2')).all()
    ):
        fields = dict(occupancy=occ.copy(), b_factor=bf.copy())
    topology, states = msm.convert(
        heavy, to_form=['molsysmt.Topology', 'molsysmt.ChemicalStates']
    )
    transport = msm.convert(
        [topology, states, Structures(coordinates=xyz.copy(), **fields)]
    )
    pdb = msm.convert(transport, to_form='string:pdb_text', pdb_chain_id='chain_id')
    rows = [r for r in pdb.splitlines() if r.startswith('ATOM  ')]
    _require(
        len(rows) == len(atoms) and list(dict.fromkeys(r[21] for r in rows)) == ids,
        role,
        'PDB transport must preserve the atom count and chain IDs.',
    )
    data = ('\n'.join(rows) + '\nEND\n').encode('ascii')
    return data, dict(
        sha256=hashlib.sha256(data).hexdigest(),
        n_atoms=len(rows),
        chain_ids=ids,
        chain_names=list(map(str, names)),
        chain_indices=chains,
        observation_fields='preserved' if fields else 'omitted',
    )


def _stage(directory, role, entries):
    directory.mkdir()
    inventory = {}
    for stem, entry in entries.items():
        _require(
            isinstance(stem, str)
            and re.fullmatch('[A-Za-z0-9][A-Za-z0-9_-]{0,63}', stem)
            and isinstance(entry, Mapping)
            and entry.keys() == {'molecular_system', 'source'},
            role,
            'Use simple stems with molecular_system and source.',
        )
        data, meta = _transport(entry['molecular_system'], role)
        label = '_'.join([stem, *meta['chain_ids']])
        inventory[label] = dict(meta, source=entry['source'])
        with (directory / (stem + '.pdb')).open('xb') as stream:
            stream.write(data)
    return _inventory(inventory, role)


def _digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def _run(command, cwd, deadline):
    """Share one deadline across the CLI and terminate its shell helpers too."""
    remaining = deadline - time.monotonic()
    if remaining <= 0:
        raise subprocess.TimeoutExpired(command, 0)
    env = dict(
        os.environ, OMP_NUM_THREADS='1', OMP_THREAD_LIMIT='1', CUDA_VISIBLE_DEVICES=''
    )
    env.pop('RUNNER', None)
    with tempfile.TemporaryFile() as log:
        with subprocess.Popen(
            command,
            cwd=cwd,
            env=env,
            start_new_session=True,
            stdin=subprocess.DEVNULL,
            stdout=log,
            stderr=subprocess.STDOUT,
        ) as proc:
            try:
                code = proc.wait(timeout=remaining)
            except BaseException:
                try:
                    os.killpg(proc.pid, process_signal.SIGKILL)
                except ProcessLookupError:
                    pass
                raise
        if code:
            log.seek(max(0, log.tell() - 4096))
            raise subprocess.CalledProcessError(code, command, output=log.read())
        log.seek(0)
        return log.read(256)


def _output(path):
    if path.is_file() and path.stat().st_size <= _MAX_BYTES:
        return path.read_bytes()
    raise FoldseekOutputError(stage=path.name, reason='Missing or oversized file.')


def _lookup(path):
    labels = {}
    for row in _output(path).splitlines():
        fields = row.split(b'\t')
        if (
            len(fields) != 3
            or not fields[0].isdigit()
            or not fields[2].isdigit()
            or not fields[1].isascii()
        ):
            raise FoldseekOutputError(stage=path.name, reason='Malformed chain lookup.')
        key, label, group = fields
        if key in labels:
            raise FoldseekOutputError(stage=path.name, reason='Duplicate chain key.')
        labels[key] = (label.decode('ascii'), group)
    groups = {}
    for label, group in labels.values():
        groups.setdefault(group, []).append(label)
    if any(len(pair) != 2 for pair in groups.values()):
        raise FoldseekOutputError(stage=path.name, reason='Incomplete chain pair.')
    return sorted(tuple(pair) for pair in groups.values())


def _lengths(directory, inventory):
    """Check all ingested chains before interpreting absent dimer rows."""
    expected = []
    sources = {}
    for label, item in inventory.items():
        stem = label.rsplit('_', 2)[0]
        expected.append(tuple(stem + '_' + c for c in item['chain_ids']))
        for chain in item['chain_ids']:
            sources[label + '_' + chain] = stem + '_' + chain
    if _lookup(directory / 'chains.lookup') != sorted(expected):
        raise FoldseekOutputError(
            stage='createdb', reason='Unmapped or missing input chains.'
        )
    pairs = _lookup(directory / 'dimers.lookup')
    dimers = {side for pair in pairs for side in pair}
    if len(dimers) != 2 * len(pairs) or any(
        a.rsplit('_', 1)[0] != b.rsplit('_', 1)[0] for a, b in pairs
    ):
        raise FoldseekOutputError(stage='createdimerdb', reason='Ambiguous dimer.')
    sides = {}
    rows = _output(directory / 'interfaces.fasta').splitlines()
    if len(rows) != 2 * len(dimers):
        raise FoldseekOutputError(
            stage='convert2fasta', reason='Incomplete interface inventory.'
        )
    for header, seq in zip(rows[::2], rows[1::2], strict=True):
        fields = header.split(b'\t')
        if (
            len(fields) != 2
            or not header.startswith(b'>')
            or not header.isascii()
            or not seq.isalpha()
            or not seq.isupper()
        ):
            raise FoldseekOutputError(
                stage='convert2fasta', reason='Invalid interface FASTA.'
            )
        side = fields[0][1:].decode('ascii')
        if (
            side not in dimers
            or side in sides
            or fields[1].decode('ascii') != sources.get(side)
        ):
            raise FoldseekOutputError(
                stage='convert2fasta', reason='Unmapped or duplicate side.'
            )
        sides[side] = len(seq)
    result = {}
    for label, item in inventory.items():
        lengths = {}
        for chain in item['chain_ids']:
            side = label + '_' + chain
            if side in sides:
                lengths[chain] = sides.pop(side)
        if len(lengths) == 1 or any(n < 4 for n in lengths.values()):
            raise FoldseekOutputError(
                stage='createinterfacedb', reason='Incomplete dimer.'
            )
        result[label] = dict(
            pdb_sha256=item['sha256'],
            chain_lengths=lengths,
            status='extracted' if lengths else 'empty',
        )
    if sides:
        raise FoldseekOutputError(stage='createinterfacedb', reason='Unexpected dimer.')
    return result


def _extract(run, root, role, inventory):
    directory = root / (role + '_extraction')
    directory.mkdir()
    run(directory, 'createdb', '../' + role, 'chains', *_SETTINGS)
    run(directory, 'createdimerdb', 'chains', 'dimers', 'tmp', *_PROFILE)
    run(directory, 'createinterfacedb', 'dimers', 'interfaces', *_PROFILE)
    run(directory, 'convert2fasta', 'interfaces', 'interfaces.fasta', '-v', '2')
    return _lengths(directory, inventory)


def _write(path, record):
    path.write_text(
        json.dumps(record, indent=2, allow_nan=False) + '\n', encoding='utf-8'
    )


@dep_digest('foldseek')
def _execute(root, output, queries, references, timeout):
    # Resolve before changing the working directory, including relative PATH entries.
    command = shutil.which('foldseek')
    if command is None:
        raise FileNotFoundError('foldseek')
    binary = Path(command).resolve(strict=True)
    queries = _stage(root / 'queries', 'queries', queries)
    references = _stage(root / 'references', 'references', references)
    digest = _digest(binary)
    deadline = time.monotonic() + timeout
    commands = []

    def run(cwd, *args):
        commands.append(dict(cwd=str(cwd.relative_to(root)), args=list(args)))
        return _run([str(binary), *args], cwd, deadline)

    version = run(root, 'version').decode('ascii').strip()
    if version not in _VERSIONS:
        raise CapabilityMismatchError(
            engine='Foldseek ' + version, capability='11-b853a93 interface search'
        )
    identity = dict(
        version=version,
        executable_sha256=digest,
        parameters=dict(
            threads=1,
            distance_threshold_angstrom=10.0,
            min_interface_residues_perchain=4,
        ),
        status='completed',
    )
    extraction = dict(schema=_EXTRACTION_SCHEMA, **identity)
    for role, inventory in [('queries', queries), ('references', references)]:
        extraction[role] = _extract(run, root, role, inventory)
    run(
        root,
        'easy-interfacesearch',
        'queries',
        'references',
        'hits',
        'tmp',
        *_PROFILE,
        '--format-mode',
        '4',
        '--format-output',
        ','.join(_HEADER),
    )
    if _digest(binary) != identity['executable_sha256']:
        raise FoldseekOutputError(
            stage='version', reason='Executable changed during search.'
        )
    for role, inventory in [('queries', queries), ('references', references)]:
        for label, entry in inventory.items():
            stem = label.rsplit('_', 2)[0]
            if _digest(root / role / (stem + '.pdb')) != entry['sha256']:
                raise FoldseekOutputError(
                    stage=role, reason='Input changed during search.'
                )
    _write(root / 'extraction.json', extraction)
    files = dict(
        chain_tsv=root / 'hits',
        complex_report=root / 'hits_report',
        extraction_report=root / 'extraction.json',
    )
    raw = [
        root / (role + '_extraction') / name
        for role in ('queries', 'references')
        for name in _EVIDENCE
    ]
    provenance = dict(
        identity,
        commands=commands,
        timeout_seconds=timeout,
        extraction_files={str(p.relative_to(root)): _digest(p) for p in raw},
    )
    for name, path in files.items():
        provenance[name + '_sha256'] = hashlib.sha256(_output(path)).hexdigest()
    metadata = dict(queries=queries, references=references, provenance=provenance)
    try:
        result = read_foldseek_interface_search(**files, **metadata, experimental=True)
    except ArgumentError as exc:
        raise FoldseekOutputError(stage='replay', reason=str(exc)) from exc
    # Publish only checked inputs and reports, with the replay metadata last.
    output.mkdir()
    for role in ('queries', 'references'):
        shutil.copytree(root / role, output / role)
    for path in [*files.values(), *raw]:
        target = output / path.relative_to(root)
        target.parent.mkdir(exist_ok=True)
        shutil.copyfile(path, target)
    _write(output / 'run.json.tmp', metadata)
    (output / 'run.json.tmp').rename(output / 'run.json')
    result['route'] = 'local_executable'
    return result


@signal(tags=['api', 'interface', 'search'])
@arg_digest(config='bindingmt._argdigest')
def run_foldseek_interface_search(
    output_directory,
    *,
    queries,
    references,
    timeout_seconds=120,
    experimental=False,
    skip_digestion=False,
):
    """Search 1 to 32 explicit dimers per role with Foldseek 11-b853a93 on PATH.

    Map each short alphanumeric stem (also '-' and '_' after the first
    character) to a dict with molecular_system and source. Supply one
    single-state MolSys containing exactly two protein chains, distinct
    chain IDs and a source.file identifier per entry. For assemblies include
    source.assembly and ordered source.copies as in read_foldseek_interface_search.

    Use experimental=True and a new output_directory. The local POSIX
    commands share a timeout of 1 to 600 seconds after transport. They run
    on one thread without downloads or fallback. Failed and timed-out
    commands raise subprocess.CalledProcessError and subprocess.TimeoutExpired.
    The directory retains both PDB inventories, hits, hits_report,
    extraction.json and run.json for offline replay. Coordinates and finite
    observation fields use the primary sites. If occupancy or B factors are
    incomplete, both are omitted on the transport copy only.

    Return the same measurements as the offline reader with route
    local_executable. Positions index extracted interfaces only.
    """
    _require(
        experimental is True,
        'experimental',
        'Opt in to experimental local interface search.',
    )
    _require(
        os.name == 'posix', 'platform', 'Local execution requires POSIX process groups.'
    )
    _require(
        type(timeout_seconds) is int and 1 <= timeout_seconds <= 600,
        'timeout_seconds',
        'Use an integer from 1 to 600.',
    )
    for role, entries in [('queries', queries), ('references', references)]:
        _require(
            isinstance(entries, Mapping) and 1 <= len(entries) <= 32,
            role,
            'Supply 1 to 32 explicit dimers per role.',
        )
    output = Path(output_directory)
    _require(
        output.parent.is_dir() and not os.path.lexists(output),
        'output_directory',
        'Use a new directory in an existing parent.',
    )
    with tempfile.TemporaryDirectory() as scratch:
        return _execute(Path(scratch), output, queries, references, timeout_seconds)
