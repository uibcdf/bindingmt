"""Reconstruct two mislabeled fields from the two frozen 7LA9 job logs."""

import argparse
import csv
import json
from hashlib import sha256
from pathlib import Path

STUDIES = {
    'openplbind-xr7-model-20261227': (
        'd014f98455ae89d5ebda0726fe3305a6ede43bf10a79641ae4a6e6dc954bbd53',
        17,
    ),
    'openplbind-7la9-leu164-20261227': (
        '6db35b88bd8a108bc21bf97fda601d14b9f09dce69048c93abfa175a61ab1078',
        8,
    ),
}


def reconstruct(data):
    print('study\tjob\texit\tseconds\tmin_available_kib\tpeak_sample_bytes\ttasks')
    for study, (digest, count) in STUDIES.items():
        directory = data / study
        table = (directory / 'SHA256SUMS').read_bytes()
        if sha256(table).hexdigest() != digest:
            raise ValueError(f'Unexpected {study} manifest')
        hashes = {
            p: h
            for h, p in (line.split('  ', 1) for line in table.decode().splitlines())
        }

        def read(name, directory=directory, hashes=hashes):
            raw = (directory / name).read_bytes()
            if sha256(raw).hexdigest() != hashes[name]:
                raise ValueError(f'Unexpected {name}')
            return raw.decode()

        jobs = json.loads(read('run.json'))['jobs']
        assert len(jobs) == count
        assert set(jobs) == {
            Path(p).stem
            for p in hashes
            if p.startswith('evidence/') and p.endswith('.tsv')
        }
        for name, job in sorted(jobs.items()):
            lines = read(f'evidence/{name}.tsv').splitlines()
            assert lines.pop() == f'{name} exit {job["exit"]} elapsed {job["seconds"]}'
            rows = list(csv.DictReader(lines, delimiter=' '))
            memory = max(int(row['cg_memory']) for row in rows)
            tasks = max(int(row['tasks']) for row in rows)
            available = min(int(row['available_kib']) for row in rows)
            assert job['peak_sample_bytes'] == max(
                int(row['free_disk_bytes']) for row in rows
            )
            assert job['tasks'] == memory and job['min_available_kib'] == available
            assert (
                0 < memory <= 12 * 2**30
                and 0 < tasks <= 128
                and available >= 16 * 2**20
            )
            print(
                study,
                name,
                job['exit'],
                job['seconds'],
                available,
                memory,
                tasks,
                sep='\t',
            )


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data', type=Path)
    reconstruct(parser.parse_args().data)
