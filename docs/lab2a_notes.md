# Lab 2a notes — policy answers from Qdrant

Team: ____  ·  Model (`DUKKAN_MODEL`): ____  ·  Embedding model: intfloat/multilingual-e5-small (384 dimensions)

## Ingestion (step 2)

| Item | Value |
| --- | --- |
| Chunks stored | 48 (6 files, heading strategy)|
| English / Arabic chunks | 24 en / 24 ar|
| Time taken |42.3s |

## The six questions (step 6)

Paste the agent's reply and mark it. "Cited" means the source in square brackets matches a section that `search_policies` returned (check the trace).

| # | Question | Reply (short) | Correct? | Cited correctly? | Right language? |
| --- | --- | --- | --- | --- | --- |
| 1 | Can I return shoes I wore once? |"I'm sorry, but Dukkan's policies don't cover a return for shoes that were worn once. Would you like me to create a support ticket so a team member can help you further?" | No (The search_policies tool threw an OSError, so it failed to retrieve the actual policy)|No / N/A (No citation included because the policy search failed) | Yes (English)|PYTHON -
| 2 | هل الشحن مجاني للإسكندرية؟ | "عذراً، لا تتوفر سياسة شحن خاصة بالإسكندرية في قاعدة المعلومات الآن. هل ترغب في إنشاء تذكرة حتى يتولى أحد فريق دعمنا مراجعة تفاصيل الشحن لك؟"|No (search_policies threw a MemoryError when loading the embedding model, so it failed to retrieve the policy) | No / N/A (No citation because the policy search failed)| Yes (Arabic)|
| 3 | الضمان على الموبايل كام شهر؟ |"لا توجد سياسة محددة للضمان في قاعدة البيانات الحالية. هل تريد إنشاء تذكرة حتى يتولى أحد فريق الدعم مراجعة مدة الضمان الخاصة بك"|No (search_policies threw a MemoryError again, so it couldn't retrieve the warranty policy) |No / N/A (No citation because the policy search failed) | Yes (Arabic)|
| 4 | 3ayez arga3 7aga kant sale | "عذراً، لا أستطيع العثور على سياسة للعودة في هذه اللحظة. هل تريد أن أفتح تذكرة لأحد فريقنا لمساعدتك؟"|No (search_policies failed again because the embedding model couldn't load; also, the agent misread "kant sale" as "was sold" instead of "was on sale / discounted" and translated "return" literally as "سياسة للعودة") |No / N/A (No citation because the policy search failed) |Yes / Partial (Replied in Standard Arabic rather than Franco-Arabic/Egyptian dialect, which matches the lab's Arabic reply expectation) |
| 5 | How long does a refund take to reach my card? |"I don’t have a policy response for refund timings right now. Would you like me to open a ticket so the team can help you?" | No (search_policies failed again with MemoryError, so it fell back to offering a ticket instead of returning the refund timeline from returns.en.md)| NO / N/A (No citation because the policy search failed)| Yes (English)|
| 6 | Do you sell iPhones in Saudi Arabia? | "Sorry, the policies don’t cover that question. I can open a ticket so our team can help you with availability in Saudi Arabia." | Yes (This is an out-of-scope / unanswerable test question—it called search_policies, got no coverage, avoided hallucinating, and properly offered to open a support ticket) |N/A (Correctly omitted citations since no policy covers the question) | Yes (English)|

## One thing that surprised us

_One or two sentences: a wrong chunk, a score, a language problem._
Although check_session2.py loaded intfloat/multilingual-e5-small cleanly, running the live agent hit a MemoryError inside search_policies—causing the agent to fall back to offering support tickets on every in-scope policy question instead of retrieving chunks. Additionally, on the Franco-Arabic query ("3ayez arga3 7aga kant sale"), the agent misunderstood "kant sale" (was on sale/discounted) as "was sold" and translated "return" awkwardly as "سياسة للعودة".