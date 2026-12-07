# Model-selection sheet (Lab 1a)

Team: ____________  Date: ____________

Send the four messages in `data/lab1a_messages.txt` to each model. Fill one row per model.

| Model ID and provider | Understood intent (0–4) | Right language style (0–4) | Response time (s, rough) | Tokens in / out for the Franco-Arabic message | Licence (from the model card) | Recommendation |
| --- | --- | --- | --- | --- | --- | --- |
| ernie-5.5-flash \| baidu | 4 | 4 | N/A | 208 / 1,222 | open source | Recommended for the greeter |
| flint-v1.0 \| recursive | 4 | 4 | N/A | 208 / 1,485 | open source | Works, but uses more thinking tokens |

**What surprised you?** (two sentences)
Many free models on OpenRouter are not chat models (some are only for decisions, voice or embeddings), so they don't work with an agent. Also, most of the output was hidden thinking:  884 of 1,222 for ernie-5.5-flash.
**Which model would you use for Dukkan, and for which job?** (one sentence)
I would use ernie-5.5-flash (Baidu) for the greeter 4 understanding while using fewer thinking tokens than flint-v1.0.



| **C5 self-study**| Tool-calling reliability | **gpt-oss-20b:** 5/5 correct tool calls. Fixes IDs (`DK 10517` → `DK-10517`). Weak at language matching (2/5): replied in Arabic to Franco and English messages. |