"""Use the upstream 1UW6 example as a Vina capability check outside BindingMT."""

from pathlib import Path

import numpy as np
import vina


def run():
    """From a working copy of the solution directory, retain the raw poses."""
    assert vina.__version__ == '1.2.7'
    engine = vina.Vina(sf_name='ad4', cpu=1, seed=123, verbosity=0)
    engine.set_ligand_from_file('1uw6_ligand.pdbqt')
    engine.load_maps('1uw6_receptor')
    engine.dock(exhaustiveness=1, n_poses=2)
    poses = engine.poses(n_poses=2, energy_range=3.0)
    coords = engine.poses(n_poses=2, energy_range=3.0, coordinates_only=True)
    energies = engine.energies(n_poses=2, energy_range=3.0)
    print('Native output', coords.shape, energies.shape)
    assert 1 <= len(coords) <= 2
    assert coords.shape == (len(energies), 15, 3)
    assert np.isfinite(coords).all() and np.isfinite(energies).all()
    assert engine.info()['seed'] == 123
    with Path('probe.pdbqt').open('x') as output:
        output.write(poses)


if __name__ == '__main__':
    run()
