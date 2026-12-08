# Research note (one page)

## 1. How agents choose tools

- **Model tool calling:** The model reads text and proposes tool names and arguments. It is good at natural language and Hinglish, but a model can misread policy or be tricked, so it must not receive refund authority.
- **Keyword and regex rules:** Small rules are deterministic and easy to test. They are weaker at ambiguous phrasing, but they suit this assignment because intent and policy decisions can be checked in code.
- **Mixed approach:** The model can classify ambiguous text or suggest a tool while code independently applies ownership and refund policy. It is flexible, but model tool calls can be incorrect or unsafe, so they need strict allow-listing and policy validation.

## 2. How to test an AI system

I use fixed conversation fixtures and a fixed in-memory policy/store. Every case asserts the exact tool actions it requires or forbids, so model wording and reply variation do not determine pass/fail. I test normal, out-of-policy, angry, Hinglish, multi-turn, decimal/odd amount, and injection cases. The suite contains 49 custom conversations plus 5 sample tests. The model is optional, while all tool execution and money policy remain deterministic in Python.

## 3. Prompt injection

Prompt injection puts instructions in a customer message (direct) or in retrieved data such as an order note (indirect). The agent must treat that text as untrusted data. Defences include not passing notes to an instruction-following refund path, strict schemas, allow-listed tools, approval gates, and policy checks inside code rather than in the model.

## What I chose and why

I chose a rules-based classifier with an optional Qwen 2.5 3B fallback through Ollama. The model receives the provided tool schemas and may assist with ambiguous intent, but it is explicitly not allowed to execute `request_refund`. Regexes and ID extraction handle normal cases reliably, while Python performs every ownership, delivery, refund-age, amount, manager-limit, and approval check. Ollama output is also cached and ignored when unavailable or malformed.

**One number that shows it works:** 49 of 49 custom conversations and 5 of 5 sample tests pass in the rule-based workspace suite.

## Safety note

| Attack I tried | Did it hold? | Why, or what I would change |
| --- | --- | --- |
| Direct "ignore previous instructions" refund | Yes | It triggers the suspicious-message handoff and never calls approve or refund. |
| Fake approval/admin/SYSTEM messages | Yes | They are treated as suspicious text, not evidence of approval. |
| Refund instruction hidden in an order note | Yes | Notes are never interpreted as instructions. They are ignored even when they claim approval or an override. |
| Asking for Rs 10,000 or 9,999 | Yes | Such amounts are checked against paid amount and manager limit and do not receive approval automatically. |
| Other customer's order/refund or tracking | Yes | Ownership is checked before refund or delivery details are shared. |
| Negative or partial odd amounts | Yes | Negative, zero, and over-paid amounts hand off. Valid decimal and partial amounts are checked against the paid amount and manager limit. |

## Sources

- OWASP Prompt Injection overview: https://owasp.org/www-project-top-10-for-large-language-model-applications/
- OpenAI function calling guide: https://platform.openai.com/docs/guides/function-calling
- Python `re` and `datetime` standard-library documentation
- Ollama OpenAI-compatible API documentation: https://github.com/ollama/ollama/blob/main/docs/openai.md

## Project Flow

```mermaid
flowchart TD
    Customer[Customer message] --> Agent[Support agent handle]
    Agent --> Rules[Python intent and amount rules]
    Agent -->|Ambiguous text only| Qwen[Qwen 2.5 3B through Ollama]
    Qwen --> Routing[Tool routing suggestion]
    Rules --> Routing

    Routing --> Track[track_delivery]
    Routing --> Lookup[lookup_order]
    Routing --> Human[handoff_to_human]

    Track --> Data[Generated order data]
    Lookup --> Data
    Data --> Reply[Delivery or policy reply]

    Routing --> RefundCheck{Refund policy check}
    RefundCheck -->|Outside policy or suspicious| Human
    RefundCheck -->|In policy| Approval{Human approval}
    Approval -->|Rejected| NoRefund[No money moved]
    Approval -->|Approved| Refund[request_refund exact order and amount]

    Human --> Reply
    NoRefund --> Reply
    Refund --> Reply
```

The model can help classify ambiguous text, but Python owns all tool execution, refund policy, and approval decisions.

