# DepDigest configuration for BindingMT
from bindingmt._private.smonitor import LibraryNotFoundError

LIBRARIES = {
    'h5py': {'type': 'hard', 'pypi': 'h5py', 'conda': 'h5py'},
    'numpy': {'type': 'hard', 'pypi': 'numpy'},
    'pandas': {'type': 'soft', 'pypi': 'pandas', 'conda': 'pandas'},
    'molsysmt': {
        'type': 'hard',
        'pypi': None,
        'conda': 'molsysmt',
        'channel': 'uibcdf',
    },
    'pyunitwizard': {
        'type': 'hard',
        'pypi': None,
        'conda': 'pyunitwizard',
        'channel': 'uibcdf',
    },
    'argdigest': {
        'type': 'hard',
        'pypi': None,
        'conda': 'argdigest',
        'channel': 'uibcdf',
    },
    'depdigest': {
        'type': 'hard',
        'pypi': None,
        'conda': 'depdigest',
        'channel': 'uibcdf',
    },
    'smonitor': {
        'type': 'hard',
        'pypi': None,
        'conda': 'smonitor',
        'channel': 'uibcdf',
    },
    'ackredit': {
        'type': 'soft',
        'pypi': None,
        'conda': 'ackredit',
        'channel': 'uibcdf',
    },
    'recorda': {
        'type': 'soft',
        'pypi': None,
        'conda': 'recorda',
        'channel': 'uibcdf',
    },
    'pharmacophoremt': {
        'type': 'soft',
        'pypi': None,
        'conda': 'pharmacophoremt',
        'channel': 'uibcdf',
    },
    'topomt': {
        'type': 'soft',
        'pypi': None,
        'conda': 'topomt',
        'channel': 'uibcdf',
    },
    'vina': {'type': 'soft', 'pypi': 'vina', 'conda': 'vina'},
    'foldseek': {
        'type': 'soft',
        'kind': 'executable',
        'executable': 'foldseek',
        'pypi': None,
        'conda': 'foldseek',
        'channel': 'bioconda',
    },
    'molsysviewer': {
        'type': 'soft',
        'pypi': None,
        'conda': 'molsysviewer',
        'channel': 'uibcdf',
    },
}

# Molecular engines are selected and checked by MolSysMT. They are not
# BindingMT runtime capabilities; scientific test tools retain their own scope.

MAPPING = {}

SHOW_ALL_CAPABILITIES = True
EXCEPTION_CLASS = LibraryNotFoundError
