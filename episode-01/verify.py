"""Independently score the committed traces, offline, using only Python 3."""
import collections
import json
from pathlib import Path
from zipfile import ZipFile

def score(path):
    totals = collections.defaultdict(collections.Counter)
    seen = collections.defaultdict(set)
    ids = set()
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
        saved = read('score.json')['summary']
        for (group, roster), selected in seen.items():
            totals[group]['coverage'] += len(selected)
        for group, actual in totals.items():
            if confirmation:
                assert dict(actual) == saved[group], (group, actual, saved[group])
            else:
                assert actual['coverage'] == sum(saved[group]['coverage'])
                assert actual['window'] == sum(saved[group]['positions'].get(str(i),0) for i in (6,7,8))
        assert len(design['tasks']) == (1000 if confirmation else 216)
        print(path.name, len(ids), 'unique API responses')
        print(json.dumps(totals, sort_keys=True, indent=2))

if __name__ == '__main__':
    for label in ('holdout', 'confirmation'):
        score(Path(__file__).parent / (label + '.zip'))
