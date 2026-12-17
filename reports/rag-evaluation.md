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
[Local model run 1](https://github.com/Jreddysdev/enterprise-ai-assistant/actions/runs/50089083153) successfully started MiniLM, Qdrant and Ollama and evaluated five questions. [Raw measured evidence](../evidence/neural-50089083153.json).

| Metric | Run 1 |
|---|---:|
| Recall@3 | 1.0 |
| MRR | 1.0 |
| Expected-source citation rate (including fallback) | 1.0 |
| Local generative answers | 3/5 |
| Extractive fallback | 2/5 |
| Unknown question abstained | true |
| Mean search + answer elapsed | 3.051 s |
| API restart persistence | skipped |

The strict all-generative assertion failed. Exact fallback causes were not recorded by the original adapter. Structured output schema, explicit fallback diagnostics and cited-only source rendering have been added; the strict gate remains. The persistence step now runs independently after successful startup even if evaluation fails. Corrective changes require runtime revalidation.

## Additional changes
React PDF upload and a synthetic PDF browser test were added after the baseline runs; these are not covered by the above results. The neural container cache is explicitly writable by its nonroot user. No paid model API or AWS resources were used.


## PDF browser verification
[Run 21](https://github.com/Jreddysdev/enterprise-ai-assistant/actions/runs/50089042508) and [run 23](https://github.com/Jreddysdev/enterprise-ai-assistant/actions/runs/50089083232) passed all four jobs and all three browser scenarios, including PDF upload and retrieval. No AWS resources or paid AI APIs were used.
