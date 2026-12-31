"""Stage a source-only repeat of the previously archived Jupyter camera control."""

import sys
from hashlib import sha256
from pathlib import Path

base = Path(sys.argv[1]) / 'candidate-jupyter-3611a93c-20261226'
workspace = Path.cwd()
manifest = (base / 'SHA256SUMS').read_bytes()
assert (
    sha256(manifest).hexdigest()
    == 'b2d69de653890a3c98cce22857557d86a0aac5a4c30cdbb6d65f931eec635b95'
)
files = {line[66:]: line[:64] for line in manifest.decode().splitlines()}


def read(name):
    data = (base / name).read_bytes()
    assert sha256(data).hexdigest() == files[name]
    return data.decode()


def write(name, text):
    (workspace / name).write_text(text)


def replace(text, start, end, new):
    i = text.index(start)
    j = text.index(end, i)
    return text[:i] + new + text[j:]


host = (
    read('host.mjs')
    .replace('receiver/molsysviewer/molsysviewer/js/', 'viewer/molsysviewer/js/')
    .replace(
        "path.join(work,'receiver/wheel-env/bin/python'),'-I'",
        "path.join(prefix,'bin/python'),'-P'",
    )
)
host = host.replace(
    "BMT_RECEIVER:path.join(work,'receiver')", "BMT_RECEIVER:path.join(work,'viewer')"
)
write('host.mjs', host)
for name in ('short.py', 'renderer.mjs'):
    write(name, read(name))
write(
    'review.mjs',
    replace(read('review.mjs'), "  phase('refusal');", '  await actions', ''),
)
actions = read('actions.mjs')
actions = replace(
    actions,
    " await runCheck('narrow'",
    " await runCheck('interactions'",
    """ await check('3ptb-reordered');
 await page.setViewportSize({width:1450,height:1050});
 await settle('original');
""",
)
actions = replace(
    actions,
    " await runCheck('retained'",
    " await cell('view.close()')",
    ' await cell("assert not attempts and \'vina\' not in sys.modules");\n',
)
write('actions.mjs', actions)
kernel = replace(
    read('kernel.py'),
    'installed = receiver',
    "assert 'vina' not in sys.modules",
    """installed=receiver
assert Path(bmt.__file__).resolve().is_relative_to(root)
assert Path(addon.__file__).resolve().is_relative_to(root)
assert Path(msv.__file__).resolve().is_relative_to(installed)
assert msv.__version__=='0.26.0+315.g35c35439'
""",
)
kernel = replace(kernel, 'assert sha(fixture /', 'assert sha(installed/', '')
kernel = kernel.replace(
    '8c9ae5681e45056a9945e5d74326ca4296bdb9a73ed67fc98727ae64413e2b24',
    '5d9c42c60586c39aa547cda1851b8b70086fc20e7b7d1ed1cc01eb86db45c1d7',
)
kernel = replace(kernel, 'def refuse_wrong():', 'def fix_camera(name):', '')
kernel = kernel.replace(
    "    save('camera-'+name,view.camera.get_snapshot())",
    """    snapshot=view.camera.get_snapshot()
    save('camera-'+name,snapshot)
    for field in ('target','position','up','radius','mode'):
        assert snapshot[field]==control['camera'][field],field""",
)
write('kernel.py', kernel)
