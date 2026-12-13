# Lab 2d — RAG evaluation

Team: ____  ·  Question set: `eval/reference_questions.jsonl`
Model (`DUKKAN_MODEL`): groq/openai/gpt-oss-20b  ·  Judge (`JUDGE_MODEL`): groq/openai/gpt-oss-20b (not set, so DUKKAN_MODEL is used)  ·  Embedding model: intfloat/multilingual-e5-small

## Scores

Paste the row that `python eval/evaluate_rag.py --label <name>` prints. Record every run, even when a score gets worse.

| Run | Questions | Hit rate @5 | MRR | Correctness | Faithfulness | Citation accuracy | What changed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| baseline-5 | 5 | 80% | 1.00 | 100% | 100% | 100% | nothing; first 5 questions only (`--limit 5`, Groq rate limit) |
| baseline | 10 | 89% | 1.00 | 100% | 90% | 100% | nothing (Lab 2a solution) |
| no-extra-claims | 10 | 89% | 1.00 | 100% | 90% | 100% | support instruction: when results are empty, claim nothing else |

## The three worst cases (step 3)

| Question ID | Failed at (retrieval / answer) | Why, in one line | Fix to try (slide 28) |
| --- | --- | --- | --- |
| R10 | answer (judge) | Not in the policies; the agent correctly said so and only offered a ticket, but the judge marked "not covered" itself as an unsupported claim. Unrelated chunks scored 0.81, just above the 0.80 threshold, so the search wasn't empty. | Use a stronger judge (`JUDGE_MODEL`); a higher threshold alone would also drop R07 |
| R05 | retrieval | Needs returns §2.3 and §3; only §3 reached the top 5, because Franco queries search both the English and Arabic docs and near-duplicate chunks crowd the top 5. The answer also replied in formal Arabic, not Franco. | Rerank more candidates with a cross-encoder |
| R07 | — (near miss) | Passed, but its best chunk scored only 0.81, the same as R10's unrelated chunks: answerable and unanswerable questions overlap at the threshold. | Rerank, or a better embedding model, to separate relevant from unrelated scores |

## The one change we made (step 4)

- Change: Added one rule to the support agent's instruction (`agents/dukkan_support/agent.py`): when search_policies returns no results, say the policies don't cover the question, offer a ticket, and claim nothing else about the topic.
- Why we expected it to help: We first assumed R10 failed because the agent added an unsupported claim to its "not covered" answer.
- Why the scores moved (one sentence, even if they got worse): Nothing moved, because the agent's R10 answer had no extra claim to remove (the judge was wrong) and the search wasn't empty anyway (unrelated chunks scored 0.81 > 0.80), so the new rule never fired.

## Spot check (judge vs us)

We read R10 and R05. R10: we disagree with the judge — the answer only says the policies don't cover instalments and offers a ticket, which the judge's own instructions count as faithful. R05: we agree it is correct and faithful, but it cites returns.ar.md §2.3, which wasn't in the top 5 shown, and it answered in formal Arabic instead of Franco — two things the judge didn't check.

## Through the coordinator (step 6)

Lab 2a question 1 ("Can I return shoes I wore once?", R04 in the reference set) through `dukkan_coordinator`: routed to returns_agent , cited returns.en.md §2.2 .
(Correct and faithful, 1/1 on every metric — the same result as through the support agent. R01 through the coordinator also passed: returns_agent, cited returns.en.md §6.2.)

## Commands we ran

    python eval/evaluate_rag.py --label baseline --delay 30 --limit 5
    python eval/evaluate_rag.py --label baseline --delay 45
    python eval/evaluate_rag.py --label no-extra-claims --delay 45
    python eval/evaluate_rag.py --agent coordinator --limit 1
    python eval/evaluate_rag.py --agent coordinator --questions eval/r04_only.jsonl

start eval\report.html