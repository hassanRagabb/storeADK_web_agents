# Lab 2d — RAG evaluation

Team: ____  ·  Question set: `eval/rag_questions.jsonl` / `eval/reference_questions.jsonl` (circle one)
Model (`DUKKAN_MODEL`): ____  ·  Judge (`JUDGE_MODEL`): ____  ·  Embedding model: ____

## Scores

Paste the row that `python eval/evaluate_rag.py --label <name>` prints. Record every run, even when a score gets worse.

| Run | Questions | Hit rate @5 | MRR | Correctness | Faithfulness | Citation accuracy | What changed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| baseline | 10 | 89% | 1.00 | 100% | 90% | 100% | nothing (Lab 2a solution) |
| no-extra-claims | 10 | 89% | 1.00 | 100% | 90% | 100% | support instruction: when results are empty, claim nothing else |

## The three worst cases (step 3)

| Question ID | Failed at (retrieval / answer) | Why, in one line | Fix to try (slide 28) |
| --- | --- | --- | --- |
| R10 | answer | Not in the policies; the agent said so but added a claim the retrieved text doesn't support, so the judge marked it unfaithful. | Tighten the instruction: when results are empty, say only that and offer a ticket |
| R05 | retrieval | Needs returns §2.3 and §3; only one reached the top 5, because Franco queries search both the English and Arabic docs and near-duplicate chunks crowd the top 5. | Rerank more candidates with a cross-encoder |
| — | — | Only two questions failed; the other eight passed every check. | — |

## The one change we made (step 4)

- Change: Added one rule to the support agent's instruction (`agents/dukkan_support/agent.py`): when search_policies returns no results, say the policies don't cover the question, offer a ticket, and claim nothing else about the topic.
- Why we expected it to help: R10's only failure was an extra, unsupported claim inside an otherwise correct "not covered" answer, so forbidding extra claims should fix faithfulness without touching retrieval.
- Why the scores moved (one sentence, even if they got worse): Nothing moved: for R10 search_policies still returned chunks above the threshold (payment/shipping text), so the "results are empty" rule never fired and the agent kept adding a claim those chunks don't support.


## Spot check (judge vs us)

Read two answers yourself. Did you agree with the judge's verdict? If not, which one and why:

## Through the coordinator (step 6)


Lab 2a question 1 ("Can I return shoes I wore once?") through `dukkan_coordinator`: routed to returns_agent , cited ____ .
(With `--agent coordinator --limit 1` the eval ran R01 instead, "How long do card refunds take after I send an item back?": routed to returns_agent, cited returns.en.md §6.2, correct and faithful — 1/1 on every metric.)

## Commands we ran
python eval/evaluate_rag.py --label baseline --delay  30 --limit 5
python eval/evaluate_rag.py --label baseline --delay 45
python eval/evaluate_rag.py --label no-extra-claims --delay 45
python eval/evaluate_rag.py --agent coordinator --limit 1