الموديل ده هيتغيّر تاني في 
C5،
 فاستخدم في 
C1 لحد C4 الموديل اللي حليت بيه 
Lab 1c عشان المقارنة تبقى صح.

## C1 — Vague docstring

**Does the model still pass DK-10517 in the right format?**
With `"""Looks up orders."""`: no. It sent `"DK 10517"` exactly as typed, with a space. With the original docstring: yes. It sent `"DK-10517"`, and its thought says "Note order ID format: DK-10517 (dash)".

**Does it ask for the ID, or guess?**
It asked for the order number in both versions and never invented one.

**Lesson:** the docstring is the only thing that tells the model how to call the tool. A vague docstring means badly formatted arguments.


## C2 — An error that raises (expected) 
error one as stop full code  and second send error as info to llm and llm ask them the missing data 
With `raise ValueError("order not found")`, "where is DK-99999?" errorcrashes the run the code: the trace shows the tool call followed by a Python error, and the customer gets no reply. With the original code, the tool returns `{"error": ...}` as data, so the model reads it and asks the customer to check the number. Tools should return errors as data so the agent can recover.


## C3 — Step limit (expected)
requst tool and no answer from llm cause MAX_LLM_CALLS=1 if u put unlimited he also can enter loop and consume the quota so u need to have experince here to know 
With `ADK_MAX_LLM_CALLS=1`, the first LLM call is used to request `get_order_status`, and the run stops with a "max LLM calls exceeded" error before the model can write an answer. Without a limit, a tool loop would keep calling the model and paying for every call until it hit a timeout or ran out of credit.

## C4 — Confirmation (expected)
The agent asks for confirmation before `create_ticket` (visible as a confirmation request in the trace). When approved, a new file appears in `data/tickets/`. When refused, no file is created.

## C5 — Another model (groq/openai/gpt-oss-20b)
All 5 conversations called the right tool (or correctly asked for the ID) with clean IDs (`DK-10517`, `DK-10533`). Nothing broke, but the language matching got worse: "where is DK-99999?" (English) was answered in Arabic, and the Franco question was answered in formal Arabic instead of Franco/Egyptian. #5 replied correctly in Egyptian dialect and asked for the order number.