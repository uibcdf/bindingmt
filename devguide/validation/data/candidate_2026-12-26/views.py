"""Reopen the original 3PTB and 181L studies with the installed add-on."""

import argparse
import json
from hashlib import file_digest
from pathlib import Path
from tempfile import TemporaryDirectory

import molsysmt as msm
import molsysviewer as msv

import bindingmt as bmt
import molsysviewer_bindingmt as addon

FILES = {
    '3ptb-retained': 'c4045ce5e9abf51f1dda70307ed76b46efd6b93f62069b3109e7d58bb8d7ac16',
    '3ptb-reordered': '586897f24800862e6a6cfc42b8f9713d25b493b13d0b2b937596be0c8eed257c',
    '181l-comparison': '44b295ff8915f9b89f3464017fb16a0decc2917b59be01cdd155db21a3bf50b2',
}


def check(path, entry):
    with bmt.h5bdm.read(path) as study:
        result = study.read_docking_result(entry=entry)
        bindings = study.verify_pose_bindings(entry=entry)
    first = bindings[0]
    if entry is None:
        shape, atoms = (5, 1), range(3220, 3233)
    elif entry.startswith('benzene_'):
        shape, atoms = (3, 1), range(1615, 1621)
    else:
        n = 4 if entry == 'p-xylene_ensemble' else 3
        shape, atoms = (n, n), range(1615, 1623)
    assert (len(result), len(bindings)) == shape
    assert first['structure_index'] == 0
    assert all(row['atom_indices'] == list(atoms) for row in bindings)
    with msv.new_view() as view:
        assert isinstance(view, msv.View) and msm.get_form(view) == 'molsysviewer.View'
        assert bmt.view(path, entry=entry, view=view) is view
        runtime = addon.ensure_runtime(view)
        tags = {r['analysis_name']: r['tag'] for r in view.interactions.records()}

        def visible():
            return {
                name: view.interactions.inspect(tag, structure_index=0)['total']
                for name, tag in tags.items()
            }

        original = visible()
        if entry is None:
            expected = 3 if 'reordered' in path.stem else 0
            assert first['pose_index'] == expected
            assert first['pose_id'] == 'pose_1' and result.poses[expected].rank == 1
            assert original == {'hbonds': 3, 'hydrophobic': 2}
            layer = view.interactions[tags['hydrophobic']]
            layer.set_filter(
                **(layer.filter | {'interaction_types': ['hydrogen_bond']})
            )
        elif entry.startswith('benzene_'):
            assert original.get('hbonds', 0) == 0 and original['hydrophobic'] == 15
        else:
            assert original == {}
        for _ in range(2):
            panel = view.addons.resolve_panel_widget('bindingmt', 'explorer')
            try:
                panel.on_mount(view)
                assert runtime.active_pose_index == first['pose_index']
                assert view.player.index == first['structure_index']
                assert (
                    runtime.result.poses[first['pose_index']].pose_id
                    == first['pose_id']
                )
                assert len(runtime.result) == len(result)
                expected_counts = original if entry else {'hbonds': 3, 'hydrophobic': 0}
                assert visible() == expected_counts
            finally:
                panel.on_unmount(view)
                panel.close()
        addon.clear_docking(view)
        assert all(view.interactions.get(tag) is None for tag in tags.values())
        if 'hydrophobic' in tags:
            stored = view.interactions.get_analysis('hydrophobic')
            assert stored.n_interactions == original['hydrophobic']
    return dict(
        original=len(result),
        mapped=len(bindings),
        pose_id=first['pose_id'],
        position=first['pose_index'] + 1,
        frame=first['structure_index'],
        counts=original,
    )


def review(saved, installed):
    for module in (bmt, addon, msv):
        assert Path(module.__file__).resolve().is_relative_to(installed.resolve())
    entries = [
        'benzene_reference_only',
        'benzene_ensemble',
        'p-xylene_reference_only',
        'p-xylene_ensemble',
    ]
    checked = {}
    for name, digest in FILES.items():
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / f'{name}.h5bdm'
            path.write_bytes((saved / path.name).read_bytes())
            with path.open('rb') as stream:
                assert file_digest(stream, 'sha256').hexdigest() == digest
            for entry in entries if name == '181l-comparison' else [None]:
                first = check(path, entry)
                assert first == check(path, entry)
                checked[entry or name] = first
                print(entry or name, first, flush=True)
            with path.open('rb') as stream:
                assert file_digest(stream, 'sha256').hexdigest() == digest
    return dict(
        bindingmt=bmt.__version__,
        molsysviewer=msv.__version__,
        molsysmt=msm.__version__,
        checks=checked,
    )


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Verification requires assertions.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('saved', type=Path)
    parser.add_argument('installed', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    results = review(args.saved, args.installed)
    with args.output.open('x') as out:
        json.dump(results, out, indent=2)
