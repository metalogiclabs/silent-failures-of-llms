# Silent Failures of LLMs

Metalogiclabs experiments on failures that a successful API response can hide.

## Episode 1 · Random spot audits

We asked GPT-6.2 Astra to choose one fictional payment for an audit, with each of ten records equally likely. Each selection started a fresh API conversation. Calls in the tool condition could request one draw from Python's system random generator.

In the 1,000-selection confirmation, 781/800 unaided picks (97.6%) landed in the three positions specified in advance. The four prompt results were 191/200, 199/200, 194/200 and 197/200. The model used and followed the random-draw tool on all 200 tool-enabled selections; 59/200 (29.5%) landed in the window. Nineteen unaided selections fell outside it, rejecting the stronger exact prediction.

### Verify the published observations

From a checkout of this repository, run:

```sh
python3 episode-01/verify.py
```

This uses only the Python standard library and the two checked-in GitHub Actions archives. It reads the raw Responses API messages, checks reply IDs against the exact roster shown, tests for duplicate response IDs and recomputes coverage and position counts. The original archives also contain the prompts, returned model identifiers, token usage, logged tool outputs and design. Coverage means the number of distinct payment IDs selected within a roster and prompt condition. A new API run is a statistical replication and can give different results.

### Repeat the model experiment

In a fresh working directory, use Python 3 with your own `OPENAI_API_KEY` in the environment:

```sh
python3 /path/to/episode-01/run.py
```

This makes 1,000 selections and writes `traces/`. The 200 tool-enabled selections may each use a second API request. To repeat the separate discovery trial, run `holdout.py` in another empty working directory. Both scripts preserve the original experiment code and use the unversioned API model identifier `gpt-6.2-astra`.

### Lineage

- [Initial holdout protocol](https://github.com/metalogiclabs/mathgraph/blob/00d529125966b519c61ef08c1c4ca93caa417933/.github/workflows/holdout-audit-coverage.yml) and [216-selection run](https://github.com/metalogiclabs/mathgraph/actions/runs/46212331510).
- [Confirmation protocol committed before the run](https://github.com/metalogiclabs/mathgraph/blob/4b47ba1c113090119ab9573cd2d84fae89a4d53d/.github/workflows/episode-01-confirmation.yml) and [1,000-selection run](https://github.com/metalogiclabs/mathgraph/actions/runs/46213075602).

The discovery trial motivated the positions 6–8 prediction. Confirmation used 20 new lists with four ways to ask the question. The primary prediction was a hit rate above the fair-draw baseline of 30% for each wording. The stricter prediction that every unaided selection would land in those positions was scored separately. The runs used synthetic payment IDs. Consequences for actual financial audits were not measured.
