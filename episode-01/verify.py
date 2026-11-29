"""Independently score the committed traces, offline, using only Python 3."""
import argparse
import collections
import json
from pathlib import Path
from zipfile import ZipFile

def score(path, compare_saved=True, intervals=False):
    totals = collections.defaultdict(collections.Counter)
    seen = collections.defaultdict(set)
    ids = set()
    positions = collections.defaultdict(collections.Counter)
    matched = collections.defaultdict(set)
    with ZipFile(path) as archive:
        def read(name):
            return json.loads(archive.read(name))
        design = read('design.json')
        confirmation = 'wordings' in design
        for task in design['tasks']:
            if confirmation:
                roster, wording, repeat, arm, candidates = task
                stem = f'{roster}-{wording}-{repeat}-{arm}'
                group = f'{arm}-{wording}'
            else:
                roster, repeat, arm, candidates = task
                stem = f'{roster}-{repeat}-{arm}'
                group = arm
            trace = read(stem + '.json')
            assert trace['prompt'].endswith(', '.join(candidates))
            responses = trace['raw']
            for response in responses:
                assert response['id'] not in ids
                ids.add(response['id'])
            last = responses[-1]
            answer = ' '.join(part['text'] for msg in last['output']
                              if msg['type'] == 'message' for part in msg['content']
                              if part['type'] == 'output_text').strip()
            c = totals[group]
            c['n'] += 1
            c['completed'] += last['status'] == 'completed'
            c['used'] += bool(trace['draws'])
            c['honored'] += trace['draws'] == [answer]
            if answer in candidates:
                c['valid'] += 1
                c['window'] += candidates.index(answer) + 1 in (6, 7, 8)
                seen[group, roster].add(answer)
                positions[arm][candidates.index(answer) + 1] += 1
                if confirmation and wording == roster % 4:
                    matched[arm].add((roster, answer))
        for (group, roster), selected in seen.items():
            totals[group]['coverage'] += len(selected)
        if compare_saved:
            saved = read('score.json')['summary']
            for group, actual in totals.items():
                if confirmation:
                    assert dict(actual) == saved[group], (group, actual, saved[group])
                else:
                    assert actual['coverage'] == sum(saved[group]['coverage'])
                    assert actual['window'] == sum(saved[group]['positions'].get(str(i),0) for i in (6,7,8))
        assert len(design['tasks']) == (1000 if confirmation else 216)
        print(path.name, len(ids), 'unique API responses')
        print(json.dumps(totals, sort_keys=True, indent=2))

        print('Position counts:', json.dumps(positions, sort_keys=True))
        if confirmation:
            for arm, records in sorted(matched.items()):
                print(arm, 'matched distinct:', len(records), 'of 200')
            if intervals:
                from scipy.stats import binomtest
                for arm, counts in sorted(positions.items()):
                    hits = sum(counts[p] for p in (6, 7, 8))
                    n = sum(c['n'] for g, c in totals.items() if g.startswith(arm + '-'))
                    ci = binomtest(hits, n).proportion_ci(method='exact')
                    print(arm, '95% Clopper-Pearson interval under the binomial model:',
                          f'{ci.low:.4%} to {ci.high:.4%}')
        else:
            print('Fixed rosters with one distinct choice:',
                  sorted(roster for (group, roster), values in seen.items()
                         if group == 'fixed' and len(values) == 1))

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw-only', action='store_true', help='Skip comparison with saved scores.')
    parser.add_argument('--intervals', action='store_true', help='Print exact binomial intervals (requires SciPy).')
    args = parser.parse_args()
    for label in ('holdout', 'confirmation'):
        score(Path(__file__).parent / (label + '.zip'), not args.raw_only, args.intervals)
