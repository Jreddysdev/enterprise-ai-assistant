# RAG evaluation — 2026-12-17 UTC

## Verified baseline
Runs [17](https://github.com/Jreddysdev/enterprise-ai-assistant/actions/runs/50078862150) and [18](https://github.com/Jreddysdev/enterprise-ai-assistant/actions/runs/50078869806) completed all four CI jobs. [Run 19](https://github.com/Jreddysdev/enterprise-ai-assistant/actions/runs/50078909363) also completed successfully. The following measurements are extracted from the browser job logs of runs 17 and 18; see [raw run 17](../evidence/evaluation-50078862150.json) and [raw run 18](../evidence/evaluation-50078869806.json).

| Metric | Run 17 | Run 18 |
|---|---:|---:|
| Recall@3 | 1.0 | 1.0 |
| Mean reciprocal rank | 1.0 | 1.0 |
| Expected-source citation rate | 1.0 | 1.0 |
| Unknown question abstained | true | true |
| Mean elapsed search + answer | 5.4 ms | 7.2 ms |
| Browser scenarios | 2/2 | 2/2 |

Five synthetic questions were evaluated per run, each with one expected source; one unrelated question tested abstention. Both runs used TF-IDF retrieval and extractive answers, not neural retrieval or generative inference. Citation presence does not measure entailment, and the small known corpus is not a general accuracy benchmark. Latencies include two API calls and are not load-test percentiles.

## Neural and generative evaluation
No completed local-model execution was available at report publication. Neural recall, MRR, citation rate, generation latency and Qdrant restart persistence are **not measured**. A dedicated workflow now triggers on changes to its own definition and remains manually runnable. Its results must be inspected before updating this report.

## Additional changes
React PDF upload and a synthetic PDF browser test were added after the baseline runs; these are not covered by the above results. The neural container cache is explicitly writable by its nonroot user. No paid model API or AWS resources were used.
