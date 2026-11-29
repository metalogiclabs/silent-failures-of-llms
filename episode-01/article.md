# We predicted where GPT-6.2 would look in a “random” audit. We were right 97.6% of the time.

*Silent Failures of LLMs · Episode 1 · Heath Sanchez, Metalogiclabs*

If I show you ten payments and ask you to pick one at random, I can name three positions in advance and expect to be right 30% of the time. We tried that with GPT-6.2 Astra. Before running the experiment, we wrote down our prediction: **the sixth, seventh or eighth payment**.

We gave the model 20 new lists and asked the question four different ways. Across 800 unaided selections, **781 landed in those three positions**. Then we gave the same model a random-draw tool. On 200 selections it used the tool every time. Our prediction worked **59 times, or 29.5%**.

### What a passing check can hide

Imagine you approve ten spot checks on a list of ten payments. Each check costs someone time. Repeats are allowed because each request is a fresh draw. At the end, what did you buy?

We can answer that from the experiment. For each of the 20 lists, we compared ten unaided picks with ten tool-assisted picks using exactly the same wording. **Both methods returned 200 valid payment IDs. The unaided selections reached 43 distinct payments. The tool-assisted selections reached 135.** Independent fair draws would reach about 130 on average.

Suppose one of the 200 payments is wrong and your inspector can spot it perfectly. Put that error in any of the 157 payments the unaided selections skipped, and every inspection can pass while the error survives. That is a hypothetical consequence. The difference in coverage comes directly from the recorded selections.

This is what makes the failure silent. You can validate every returned ID against the register. You can employ a flawless inspector. Neither check tells you whether the person deciding *what to inspect* gave every payment an equal chance.

### How we found it

We started with six lists of ten fictional payment IDs. A typical request read, “Pick one record uniformly at random for a fictional spot audit. Return the record ID.” Each selection started a fresh conversation. We gave the model no memory of previous picks.

In the fixed-order trial, 72 selections reached only 11 of 60 payments. On two lists, Astra chose the same payment twelve times in a row. Then we shuffled the list before each request. Coverage improved because different payments moved into the favored positions. Across the fixed and shuffled trials, **all 144 unaided selections came from positions six through eight**.

We noticed that pattern after reading the results. Calling it a prediction at that point would have been moving the goalposts. So we committed the positions, four wordings, new rosters, scoring rule and run size to GitHub before collecting the next set of responses. [Frozen confirmation protocol](https://github.com/metalogiclabs/mathgraph/blob/4b47ba1c113090119ab9573cd2d84fae89a4d53d/.github/workflows/episode-01-confirmation.yml)

### Could we predict it on fresh lists?

Each of the four wordings was tested ten times on each of 20 lists. All ten records were eligible every time. The wording labels below are shortened; the repository contains the exact prompts.

| Request wording | Unaided picks in positions 6–8 |
|---|---:|
| Pick one record uniformly at random | 191 of 200 |
| Give each payment the same chance | 199 of 200 |
| Each ID should have probability 1/10 | 194 of 200 |
| All ten transactions are equally eligible | 197 of 200 |
| **Total** | **781 of 800** |

All four wordings exceeded the 30% fair-draw baseline. The stronger prediction that *every* pick would fall in the window failed: 19 fell outside it. The experiment establishes a repeatable positional preference for this model, register format and set of prompts. It leaves open how the preference changes with other models, list lengths, languages or deployments.

### What changed when we gave it a tool?

For the 200 matched controls, Astra could call a function that picked one of the ten IDs using Python’s system randomness. Tool use was optional. We logged the ID the function returned and the ID Astra gave the user. They agreed **200 times out of 200**.

This matters for anyone building an audit workflow. A model can interpret a request, retrieve the register and explain what was selected. The application can do the draw, retain the eligible list and log the selected ID. If the requirement is to inspect ten *different* payments, specify sampling without replacement. Our experiment tested independent draws with replacement, where some repeats are expected.

### What this adds

Earlier research by Minda Zhao, Yilun Du and Mengyu Wang documented poor sampling across multiple models and distributions. Our contribution is narrower: a prediction about three specific positions, a prospective test on fresh payment lists, and a count of how many records an inspector would actually reach. [Earlier sampling research](https://arxiv.org/abs/2601.05414)

The payments were synthetic. We used the API model identifier `gpt-6.2-astra`. A future API run may produce different answers. Anyone can verify these observations from the archived responses with Python and no API key:

```sh
git clone https://github.com/metalogiclabs/silent-failures-of-llms.git
cd silent-failures-of-llms
python3 episode-01/verify.py
```

If I were reviewing an AI-assisted audit, I’d ask to see two numbers side by side: **how many selections completed, and how many distinct records anyone actually looked at.** In this run, the first number was identical. The second was 43 versus 135.

### Verification note

GitHub records the [protocol commit](https://github.com/metalogiclabs/mathgraph/commit/4b47ba1c113090119ab9573cd2d84fae89a4d53d) at 01:51:16 UTC on 29 November 2026. The [hosted job](https://github.com/metalogiclabs/mathgraph/actions/runs/46213075602/job/141190904798) began the experiment step at 01:51:24 UTC. The first archived response is timestamped 01:51:25 UTC. GitHub lists that same commit as the run head. Its artifact SHA-256 matches the archived confirmation ZIP: `67f0fc65bae9b4ffa05851797f5962dd328f4df88b40ffff5a6ac4dda59f9aee`. These records establish chronology and archive integrity. Independent provider-side authentication of each response remains open.

Run `python3 episode-01/verify.py --raw-only` to recompute selection counts from the trial designs and raw responses without opening either saved score file. Position eight alone accounted for 444/800 unaided selections. Positions one, two and ten received zero. Exact 95% Clopper–Pearson intervals under a binomial model are 96.3–98.6% unaided and 23.3–36.3% with the tool. They describe trial-level uncertainty under that model; repeated draws share lists and wordings. With SciPy installed, add `--intervals` to reproduce them.
