"""Local Foldseek execution is optional. Only the explicit live gate needs the CLI."""

import json
import os
import subprocess
import sys
import time
from hashlib import sha256

import numpy as np
import pytest

import bindingmt as bmt
from bindingmt import interface_search_local as local
from bindingmt.exceptions import (
    ArgumentError,
    CapabilityMismatchError,
    FoldseekOutputError,
    LibraryNotFoundError,
)

pytestmark = pytest.mark.skipif(
    os.name != 'posix', reason='Requires POSIX process groups.'
)


def _entry(name):
    return dict(molecular_system=object(), source=dict(file='identifier/' + name))


@pytest.fixture
def case(tmp_path, monkeypatch):
    """Stub only the transport and CLI for deterministic workflow failures."""
    monkeypatch.setenv('PATH', str(tmp_path))

    def transport(system, role):
        data = role.encode()
        return data, dict(chain_ids=['A', 'B'], sha256=sha256(data).hexdigest())

    monkeypatch.setattr(local, '_transport', transport)
    return dict(
        output_directory=tmp_path / 'run',
        queries={'q_1': _entry('one')},
        references={'ref': _entry('two')},
        experimental=True,
    )


def _provider(monkeypatch, tmp_path, *, empty=False, corrupt=None):
    binary = tmp_path / 'foldseek'
    binary.write_bytes(b'controlled stub')
    binary.chmod(0o700)
    calls = []

    def command(argv, cwd, deadline):
        path, stage, *args = argv
        assert path == str(binary)
        calls.append((stage, deadline))
        stem = 'ref' if cwd.name == 'references_extraction' else 'q_1'
        if stage == 'version':
            return b'11.b853a93\n'
        if stage == 'easy-interfacesearch':
            (cwd / 'hits').write_text('\t'.join(local._HEADER) + '\n')
            (cwd / 'hits_report').write_bytes(b'')
        if stage in (
            'createdb',
            'createdimerdb',
            'createinterfacedb',
            'easy-interfacesearch',
        ):
            assert args[args.index('--threads') + 1] == '1'
        if stage in ('createdimerdb', 'createinterfacedb', 'easy-interfacesearch'):
            assert args[args.index('--distance-threshold') + 1] == '10'
            assert args[args.index('--min-interface-residues-perchain') + 1] == '4'
        if stage == 'createdb':
            (cwd / 'chains.lookup').write_text(f'0\t{stem}_A\t0\n1\t{stem}_B\t0\n')
        if stage == 'createdimerdb':
            pairs = f'0\t{stem}_A_B_A\t0\n1\t{stem}_A_B_B\t0\n'
            (cwd / 'dimers.lookup').write_text('' if empty and stem == 'q_1' else pairs)
        if stage == 'convert2fasta':
            fasta = (
                f'>{stem}_A_B_A\t{stem}_A\nAAAAA\n>{stem}_A_B_B\t{stem}_B\nAAAAAAAAA\n'
            )
            (cwd / 'interfaces.fasta').write_text(
                '' if empty and stem == 'q_1' else fasta
            )
        if corrupt:
            corrupt(stage, cwd)
        return b''

    monkeypatch.setattr(local, '_run', command)
    return calls


@pytest.mark.parametrize(
    'empty,status', [(True, 'no_interface_extracted'), (False, 'no_reported_match')]
)
def test_controlled_search_and_engine_free_replay(
    case, monkeypatch, tmp_path, empty, status
):
    calls = _provider(monkeypatch, tmp_path, empty=empty)
    result = bmt.run_foldseek_interface_search(**case)
    assert result['route'] == 'local_executable'
    assert result['comparisons'] == [
        dict(query='q_1_A_B', target='ref_A_B', status=status, hit_indices=[])
    ]
    assert result['extraction']['queries']['q_1_A_B']['chain_lengths'] == (
        {} if empty else {'A': 5, 'B': 9}
    )
    assert (
        result['provenance']['executable_sha256']
        == sha256(b'controlled stub').hexdigest()
    )
    assert len(calls) == 10 and len({deadline for stage, deadline in calls}) == 1
    assert [c['args'][0] for c in result['provenance']['commands']] == [
        stage for stage, _ in calls
    ]
    out = case['output_directory']
    for rel, digest in result['provenance']['extraction_files'].items():
        assert sha256((out / rel).read_bytes()).hexdigest() == digest
    assert (out / 'queries/q_1.pdb').read_bytes() == b'queries'
    metadata = json.loads((out / 'run.json').read_text())
    monkeypatch.setenv('PATH', '')
    replay = bmt.read_foldseek_interface_search(
        out / 'hits',
        out / 'hits_report',
        extraction_report=out / 'extraction.json',
        **metadata,
        experimental=True,
    )
    assert replay == dict(result, route='saved_local_reports')
    assert len(calls) == 10
    with pytest.raises(ArgumentError, match='output_directory'):
        bmt.run_foldseek_interface_search(**case)


def test_missing_command_has_only_the_supported_route(case):
    with pytest.raises(LibraryNotFoundError) as exc:
        bmt.run_foldseek_interface_search(**case)
    assert 'conda install -c bioconda foldseek' in str(exc.value)
    assert 'pip install' not in str(exc.value)
    assert not case['output_directory'].exists()


@pytest.mark.parametrize(
    'bad',
    [
        dict(experimental=False),
        dict(timeout_seconds=True),
        dict(timeout_seconds=601),
        dict(timeout_seconds=0),
        dict(queries={}),
        dict(references={'../ref': _entry('ref')}),
        dict(queries={'q': dict(molecular_system=object(), source={})}),
        dict(queries={str(i): _entry(str(i)) for i in range(33)}),
    ],
)
def test_invalid_requests_never_start_a_command(case, monkeypatch, tmp_path, bad):
    calls = _provider(monkeypatch, tmp_path)
    with pytest.raises(ArgumentError):
        bmt.run_foldseek_interface_search(**dict(case, **bad))
    assert calls == [] and not case['output_directory'].exists()


@pytest.mark.parametrize(
    'stage,filename,content',
    [
        ('createdb', 'chains.lookup', b'0\tq_1_A\t0\n'),
        ('createdb', 'chains.lookup', b'0\tq_1_A\t0\n1\tq_1_C\t0\n'),
        ('createdb', 'chains.lookup', b'0\tq_1_A\t0\n0\tq_1_B\t0\n'),
        ('createdb', 'chains.lookup', b'bad'),
        ('createdimerdb', 'dimers.lookup', b''),
        ('convert2fasta', 'interfaces.fasta', b''),
        (
            'convert2fasta',
            'interfaces.fasta',
            b'>q_1_A_B_A\tq_1_A\nAAAA\n>q_1_A_B_B\tq_1_A\nAAAA\n',
        ),
        (
            'convert2fasta',
            'interfaces.fasta',
            b'>q_1_A_B_A\tq_1_A\nAAA\n>q_1_A_B_B\tq_1_B\nAAAA\n',
        ),
        ('easy-interfacesearch', 'hits_report', None),
        ('easy-interfacesearch', 'hits', b''),
        ('easy-interfacesearch', 'hits_report', b'partial\n'),
    ],
)
def test_silent_native_failure_never_becomes_an_empty_result(
    case, monkeypatch, tmp_path, stage, filename, content
):
    def corrupt(step, cwd):
        if step == stage:
            if content is None:
                (cwd / filename).unlink()
            else:
                (cwd / filename).write_bytes(content)

    _provider(monkeypatch, tmp_path, corrupt=corrupt)
    with pytest.raises(FoldseekOutputError) as exc:
        bmt.run_foldseek_interface_search(**case)
    assert exc.value.code == 'BMT-E015'
    assert not case['output_directory'].exists()


def test_wrong_version_and_replaced_executable(case, monkeypatch, tmp_path):
    _provider(monkeypatch, tmp_path)
    monkeypatch.setattr(local, '_run', lambda *a: b'unknown')
    with pytest.raises(CapabilityMismatchError):
        bmt.run_foldseek_interface_search(**case)
    _provider(
        monkeypatch,
        tmp_path,
        corrupt=lambda step, cwd: (tmp_path / 'foldseek').write_bytes(b'changed'),
    )
    with pytest.raises(FoldseekOutputError, match='changed'):
        bmt.run_foldseek_interface_search(**case)
    assert not case['output_directory'].exists()


def test_timeout_and_command_failure_keep_native_identity(tmp_path):
    with pytest.raises(subprocess.CalledProcessError) as exc:
        local._run(
            [sys.executable, '-I', '-c', 'raise SystemExit("native failure")'],
            tmp_path,
            time.monotonic() + 10,
        )
    assert b'native failure' in exc.value.output
    with pytest.raises(subprocess.TimeoutExpired):
        local._run(['unstarted'], tmp_path, time.monotonic() - 5)
    with pytest.raises(subprocess.TimeoutExpired):
        local._run(
            [sys.executable, '-I', '-c', 'import time; time.sleep(20)'],
            tmp_path,
            time.monotonic() + 0.2,
        )


def test_transport_uses_ids_and_preserves_missing_observations():
    import molsysmt as msm

    protein = msm.extract(
        msm.convert(msm.systems['T4 lysozyme L99A']['t4_lysozyme_L99A.h5msm']),
        selection='molecule_type=="protein" and group_index<20',
    )
    moved = msm.structure.translate(
        protein, translation=bmt.pyunitwizard.quantity([5.0, 0.0, 0.0], 'nm')
    )
    source = msm.merge([protein, moved])
    msm.set(source, element='chain', chain_id=['A', 'B'])
    msm.set(source, element='chain', chain_name=['A', 'A'])
    occ = np.ones((1, msm.get(source, n_atoms=True)))
    occ[0, 0] = np.nan
    msm.set(source, element='atom', occupancy=occ.copy())
    coordinates = msm.get(source, element='atom', coordinates=True).copy()
    data, meta = local._transport(source, 'queries')
    assert meta['chain_names'] == ['A', 'A']
    assert meta['chain_ids'] == ['A', 'B'] and meta['chain_indices'] == [0, 1]
    assert meta['observation_fields'] == 'omitted'
    assert {chr(r[21]) for r in data.splitlines() if r.startswith(b'ATOM  ')} == {
        'A',
        'B',
    }
    np.testing.assert_array_equal(msm.get(source, element='atom', occupancy=True), occ)
    assert (msm.get(source, element='atom', coordinates=True) == coordinates).all()
    with pytest.raises(ArgumentError, match='two protein chains'):
        local._transport(protein, 'queries')
    msm.set(source, element='chain', chain_id=['A', 'A'])
    with pytest.raises(ArgumentError, match='chain IDs'):
        local._transport(source, 'queries')


def test_changed_transport_is_not_published(case, monkeypatch, tmp_path):
    def corrupt(step, cwd):
        if step == 'easy-interfacesearch':
            (cwd / 'queries/q_1.pdb').write_bytes(b'changed')

    _provider(monkeypatch, tmp_path, corrupt=corrupt)
    with pytest.raises(FoldseekOutputError, match='Input changed'):
        bmt.run_foldseek_interface_search(**case)
    assert not case['output_directory'].exists()


@pytest.mark.parametrize(
    'error',
    [
        subprocess.TimeoutExpired(['foldseek'], 1),
        subprocess.CalledProcessError(1, ['foldseek']),
    ],
)
def test_failed_execution_does_not_publish_a_partial_run(
    case, monkeypatch, tmp_path, error
):
    _provider(monkeypatch, tmp_path)
    run = local._run

    def fail(command, cwd, deadline):
        if command[1] == 'easy-interfacesearch':
            (cwd / 'hits').write_text('partial')
            raise error
        return run(command, cwd, deadline)

    monkeypatch.setattr(local, '_run', fail)
    with pytest.raises(type(error)) as caught:
        bmt.run_foldseek_interface_search(**case)
    assert caught.value is error
    assert not case['output_directory'].exists()
