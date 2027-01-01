# ruff: noqa: E402,I001
"""
BindingMT
Reproducible molecular binding modelling for MolSysSuite.
"""

from ._version import __version__


def __print_version__():
    print('BindingMT version ' + __version__)


from ._pyunitwizard import pyunitwizard

from smonitor.integrations import ensure_configured
from ._private.smonitor import PACKAGE_ROOT

ensure_configured(PACKAGE_ROOT)

from . import exceptions, free_energy, h5bdm

from .core import (
    BindingSite,
    ContactFootprint,
    BindingInterface,
    BoxRegion,
    DockingPose,
    DockingProblem,
    DockingProtocol,
    DockingResult,
    DockingOutcome,
    SearchDomain,
    VinaProtocol,
    audit_result,
    audit_pose,
    characterize_interface,
    verify_captured_inputs,
)
from .dock import dock
from .binding_request import BindingRequest, export_binding_request
from .site_ensemble import export_site_ensemble, read_site_ensemble
from .chemical_interfaces import (
    characterize_interface_interactions,
    build_interface_pharmacophore,
)
from .contacts import calculate_interface_contacts
from .interface_energies import measure_interface_energies
from .interface_energy_comparison import compare_interface_energies
from .interface_model_pairs import compare_interface_model_pairs
from .interface_models import compare_interface_models
from .interface_changes import measure_interface_changes
from .interface_ensemble import InterfaceEnsembleAnalysis, analyze_interface_ensemble
from .burial_sampling import compare_burial_sampling
from .interface_reference import assess_interface_against_reference
from .interface_search import read_foldseek_interface_search
from .interface_search_local import run_foldseek_interface_search
from .rigid_body import sample_rigid_body_poses
from .rigid_trials import replay_rigid_body_trial, screen_rigid_body_trials
from .template_complex import model_complex_from_template
from .burial import calculate_interface_burial
from .batch import dock_many
from .score import score
from .core_motion import evaluate_core_motion
from .evaluation import evaluate_redocking
from .aggregation import compare_redocking, evaluate_reranking, summarize_redocking
from .comparison import compare_scores
from .water_docking import compare_fixed_water_docking
from .water_probes import select_water_probe_site, summarize_water_probes
from .water_sites import classify_water_sites
from .water_evaluation import evaluate_water_sites
from .water_screening import screen_water_sites
from .water_comparison import compare_water_docking
from .water_recovery import compare_water_recovery
from .interactions import PoseInteractions, bind_interactions
from .engines import DockingBackend, VinaBackend, validate_autodock4_maps
from .preparation import (
    PreparedLigand,
    PreparedReceptor,
    assess_preparation,
    audit_preparation_charges,
    prepare_ligand,
    prepare_receptor,
)
from .view import show, view

__all__ = [
    'BindingSite',
    'BindingRequest',
    'export_binding_request',
    'export_site_ensemble',
    'read_site_ensemble',
    'characterize_interface_interactions',
    'build_interface_pharmacophore',
    'ContactFootprint',
    'calculate_interface_contacts',
    'measure_interface_energies',
    'compare_interface_energies',
    'compare_interface_models',
    'compare_interface_model_pairs',
    'measure_interface_changes',
    'InterfaceEnsembleAnalysis',
    'analyze_interface_ensemble',
    'compare_burial_sampling',
    'assess_interface_against_reference',
    'read_foldseek_interface_search',
    'run_foldseek_interface_search',
    'sample_rigid_body_poses',
    'screen_rigid_body_trials',
    'replay_rigid_body_trial',
    'model_complex_from_template',
    'calculate_interface_burial',
    'BindingInterface',
    'characterize_interface',
    'exceptions',
    'free_energy',
    'h5bdm',
    'PoseInteractions',
    'bind_interactions',
    'compare_scores',
    'compare_fixed_water_docking',
    'summarize_water_probes',
    'select_water_probe_site',
    'classify_water_sites',
    'evaluate_water_sites',
    'screen_water_sites',
    'compare_water_docking',
    'compare_water_recovery',
    'summarize_redocking',
    'compare_redocking',
    'evaluate_reranking',
    'evaluate_redocking',
    'evaluate_core_motion',
    'dock_many',
    'DockingOutcome',
    'audit_pose',
    'assess_preparation',
    'audit_preparation_charges',
    'audit_result',
    'verify_captured_inputs',
    '__version__',
    '__print_version__',
    'pyunitwizard',
    'SearchDomain',
    'BoxRegion',
    'DockingPose',
    'DockingResult',
    'DockingProblem',
    'DockingProtocol',
    'VinaProtocol',
    'DockingBackend',
    'VinaBackend',
    'validate_autodock4_maps',
    'PreparedReceptor',
    'prepare_receptor',
    'PreparedLigand',
    'prepare_ligand',
    'dock',
    'score',
    'show',
    'view',
]

# The unit policy is declared when this package is imported, not on first use.
from . import _pyunitwizard  # noqa: E402,F401
