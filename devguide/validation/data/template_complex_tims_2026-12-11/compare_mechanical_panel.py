"""Join the frozen response rankings to independent database rows, by author axis."""

import argparse
import json
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from statistics import median

import numpy as np
from sabueso.core.interface_mutations import interface_mutations_view
from sabueso.core.quantities import quantity_node
from sabueso.mappings.skempi import MUTATION
from sabueso.tools.db.skempi import FixtureSKEMPIClient
from summarize_mechanics import _rank, _rho, profile

_RELEASE = '76f8e60d09eaa4f05fb265063886859a86895c0b2fb225e31fe82928a883972d'


def _number(value):
    try:
        result = float(value)
    except (ValueError, TypeError):
        return None
    return result if np.isfinite(result) and result > 0 else None


def _eligibility(row, pdb, identities, members):
    if row['#Pdb'] != f'{pdb}_A_B':
        return 'other_partner_assignment', None
    change = row['Mutation(s)_PDB'].strip()
    if ',' in change:
        return 'multiple_changes', None
    m = MUTATION.fullmatch(change)
    if not m:
        return 'unparsed', None
    original, chain, number, insertion, target = m.groups()
    if target != 'A' or original == 'A':
        return 'not_single_to_alanine', None
    if insertion:
        return 'insertion_code', None
    match = identities.get((chain, number), [])
    if len(match) != 1:
        return 'unmapped_or_ambiguous', None
    identity = match[0]
    if identity['amino_acid'] != original:
        return 'original_mismatch', None
    g = identity['group_index']
    if g not in members:
        return 'outside_reference_contacts', g
    if not _number(row['Temperature']):
        return 'missing_or_assumed_temperature', g
    if any(not _number(row[k]) for k in ['Affinity_mut (M)', 'Affinity_wt (M)']):
        return 'unavailable_or_bounded_affinity', g
    return 'included', g


def _values(rows, pdb, records):
    identities = defaultdict(list)
    for site in records['identities']:
        identities[site['chain_id'], site['group_id']].append(site)
    members = {n['group_index'] for n in records['networks']['12']['nodes']}
    ledger = []
    measures = []
    for i, row in enumerate(rows):
        reason, g = _eligibility(row, pdb, identities, members)
        ledger.append(
            dict(
                pdb_row_index=i,
                status=reason,
                group_index=g,
                mutation=row['Mutation(s)_PDB'],
                temperature=row['Temperature'],
                mutant=row['Affinity_mut (M)'],
                reference=row['Affinity_wt (M)'],
                citation=row['Reference'],
                method=row['Method'],
                notes=row.get('Notes'),
            )
        )
        if reason == 'included':
            measures.append(
                dict(
                    pdb_row_index=i,
                    group_index=g,
                    temperature=quantity_node(float(row['Temperature']), 'kelvin'),
                    affinity=dict(
                        mutant=quantity_node(float(row['Affinity_mut (M)']), 'molar'),
                        wild_type=quantity_node(float(row['Affinity_wt (M)']), 'molar'),
                    ),
                )
            )
    view = interface_mutations_view(
        {'annotations.interface_mutations': {'value': measures}}
    )
    grouped = defaultdict(list)
    for item in view['items']:
        assert (
            'ddg_relation' not in item and item['ddg']['unit'] == 'kilocalorie / mole'
        )
        grouped[item['group_index']].append(item['ddg']['value'])
        ledger[item['pdb_row_index']]['ddg'] = item['ddg']
    return dict(
        rule=view['rule'],
        ledger=ledger,
        counts=dict(Counter(x['status'] for x in ledger)),
    ), grouped


def _agreement(values, experimental):
    rank = _rank(values)
    observed = _rank(experimental)
    differences = (rank[:, None] - rank) * (observed[:, None] - observed)
    upper = differences[np.triu_indices(len(rank), k=1)]
    return dict(
        rho=_rho(values, experimental),
        ranks=rank.tolist(),
        concordant=int((upper > 0).sum()),
        discordant=int((upper < 0).sum()),
        ties=int((upper == 0).sum()),
    )


def _strata(ledger, sites, scores):
    """Post hoc sensitivity to pooling different studies, with no reselection."""
    records = defaultdict(lambda: defaultdict(list))
    for row in ledger:
        if row['status'] == 'included':
            records[row['citation'], row['method']][row['group_index']].append(
                row['ddg']['value']
            )
    positions = {site: i for i, site in enumerate(sites)}
    result = []
    for (source, method), groups in sorted(records.items()):
        axis = sorted(groups)
        observations = [median(groups[g]) for g in axis]
        result.append(
            dict(
                citation=source,
                method=method,
                sites=axis,
                rho={
                    name: _rho(
                        [item['values'][positions[g]] for g in axis], observations
                    )
                    for name, item in scores.items()
                },
            )
        )
    return result


def _check_axes(record, key):
    baseline = record['baseline']
    assert baseline['provenance']['pdb'] == key
    assert baseline['changes']['ackredit']['status'] == 'tracked'
    groups = baseline['changes']['reference_group_pairs']
    first = record['networks']['12']
    identities = record['identities']
    assert [i['group_index'] for i in identities] == list(range(len(identities)))
    for cutoff in ('12', '15'):
        block = record['networks'][cutoff]
        assert block['cutoff_angstrom'] == int(cutoff)
        assert block['group_pairs'] == groups == block['node_pairs']
        for field in (
            'nodes',
            'coordinates_sha256_nm',
            'atom_indices',
            'reference_distances_nm',
        ):
            assert block[field] == first[field]
        assert len(block['atom_indices']) == len(identities)
        for node in block['nodes']:
            index = node['group_index']
            assert node['atom_index'] == block['atom_indices'][index]
            for field in ('chain_id', 'group_id'):
                assert node[field] == identities[index][field]


def compare(path, rows):
    data = json.loads(path.read_text())
    _check_axes(data, path.stem.upper())
    out, grouped = _values(rows, path.stem.upper(), data)
    out['prediction_sha256'] = sha256(path.read_bytes()).hexdigest()
    out['sites'] = sites = sorted(grouped)
    out['records_per_site'] = [len(grouped[g]) for g in sites]
    out['ddg_median_kcal_mol'] = experimental = [median(grouped[g]) for g in sites]
    out['measured_ranks'] = _rank(experimental).tolist()
    scores = {}
    for cutoff, baseline in data['networks'].items():
        if baseline['network']['status'] != 'evaluated':
            out.setdefault('unavailable', {})[cutoff] = baseline['network']
            continue
        for k, window in profile(baseline).items():
            axis = {entry['group_index']: entry for entry in window['sites']}
            for field in ['contacts', 'burial_nm2', 'rms']:
                name = f'{cutoff}/{k}' if field == 'rms' else field
                values = [axis[g][field] for g in sites]
                entry = dict(values=values, **_agreement(values, experimental))
                assert scores.setdefault(name, entry) == entry
    out['predictions'] = scores
    out['by_study_exploratory'] = _strata(out['ledger'], sites, scores)
    print(
        path.stem,
        len(rows),
        out['counts'],
        len(sites),
        {k: v['rho'] for k, v in scores.items()},
    )
    return out


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('fixtures', type=Path)
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError('Enable Python assertions for the study.')
    paths = [args.folder / f'{name}.json' for name in ('1a4y', '1a22')]
    assert all(p.is_file() for p in paths)
    client = FixtureSKEMPIClient(args.fixtures)
    assert sha256(client.path.read_bytes()).hexdigest() == _RELEASE
    records = client.mutations([p.stem.upper() for p in paths])
    assert not records['missing']
    report = dict(
        skempi_sha256=_RELEASE,
        version=records['version'],
        results={p.stem: compare(p, records['record'][p.stem.upper()]) for p in paths},
    )
    with (args.folder / 'comparison.json').open('x') as output:
        json.dump(report, output, allow_nan=False, sort_keys=True, indent=2)
        output.write('\n')
