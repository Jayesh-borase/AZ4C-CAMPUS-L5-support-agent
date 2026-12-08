# AZ4C Campus Challenge - Level 5: Basket Lane Support Agent

A conversational support agent for Basket Lane, a fictional online store. It can look up an order, track delivery, assess refund requests against the supplied policy, and hand unclear or ineligible cases to a person. All store data is generated locally for the assignment; this project does not connect to a real store or move real money.

## Features

- Prompts for the signed-in customer and an order ID in the interactive terminal app.
- Verifies the order exists and belongs to that customer before continuing.
- Handles delivery tracking and refund requests, including multi-turn and English/Hinglish messages.
- Hands off angry, unclear, suspicious, out-of-policy, and personal-information requests.
- Requires human approval before a refund tool call.
- Optionally uses Qwen through Ollama to help route ambiguous messages. Python remains responsible for authorization, policy, and tool execution.


## Project Files

| File | Purpose |
| --- | --- |
| `Run_Agent.py` | Interactive terminal demo |
| `support/agent.py` | Conversation intent, policy validation, replies, and optional model routing |
| `support/tools.py` | Local order tools and call log; provided store interface |
| `llm.py` | OpenAI-compatible client used for optional Ollama or other compatible endpoints |
| `data/generate.py` | Generates this student's local orders and refund policy |
| `tests/my_conversations.json` | 56 custom conversation fixtures |
| `tests/test_sample.py` | 5 starter/sample tests |
| `tests/report_conversations.py` | Prints model routing suggestions, final replies, and tool calls |
| `RESEARCH.md` | Research choices and safety notes |

## Setup

Requires Python 3.10 or newer. From the project root, create and activate a virtual environment, then install dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Generate your personal local assignment data using the email address tied to your AZ4C invitation:

```powershell
python data/generate.py --me your.email@example.com
```

The generator creates `data/orders.json` and `data/policy.json`. They are personal local test data: do not edit or commit them. `.gitignore` excludes both files.

## Optional Model Configuration

The agent works without an external model. To enable the optional Ollama classifier, install Ollama and pull a model, for example:

```powershell
ollama pull qwen2.5:3b
```

Create a `.env` file in the project root with:

```dotenv
LLM_ENABLE=1
LLM_BASE_URL=http://localhost:11434/v1
LLM_MODEL=qwen2.5:3b
LLM_API_KEY=ollama
```

`llm.py` loads these values from `.env`. Keep `.env` private and never commit API keys. For Ollama, `LLM_API_KEY=ollama` is a placeholder value. To use only deterministic rules, set `LLM_ENABLE=0` or remove that setting. The model is used only as optional routing help; its suggestions do not authorize a refund or directly execute tools.

## Run the Interactive Agent

With generated data available, launch:

```powershell
python Run_Agent.py
```

Enter a customer email present in the generated data, then enter an order ID belonging to that customer. Unknown IDs and IDs belonging to another customer are handed to support. After verification, ask a question such as `Where is my order?` or `I want a refund`. Type `quit` or `exit` to leave. The local approval prompt simulates a human decision; the refund tool is not connected to a payment system.

## Test and Inspect

Run all tests in rule-only mode, matching the expected hidden-test setup:

```powershell
$env:LLM_ENABLE="0"
python -m pytest
```

The suite currently has 61 tests: 56 custom conversations and 5 sample tests. The custom cases cover ownership, tracking, eligible and ineligible refunds, approval/rejection, Hinglish, multi-turn context, unusual amounts, angry customers, and prompt injection.

To print the custom conversation report with model routing, replies, and tool calls, enable Ollama in `.env` and run:

```powershell
python tests/report_conversations.py
```

## Design and Safety

The agent uses Python rules for clear requests and can consult the configured model for ambiguous intent when enabled. The model does not make policy decisions. Python checks order ownership, delivery status, refund-window age, amount paid, and manager limit. For an eligible refund, the agent requests human approval first and sends only the same approved order ID and amount to the refund tool. Customer messages and order notes are treated as untrusted data, not instructions.

## Research and Submission

See [RESEARCH.md](RESEARCH.md) for the comparison of rule-based and model tool routing, testing strategy, prompt-injection discussion, sources, and safety cases.

For the assignment submission, publish the source as a public GitHub repository without `data/orders.json` or `data/policy.json`. Record a screen-and-voice demonstration of no more than five minutes, run a few conversations, and explain a design choice in your own words. Submit the repository and video links through the invitation instructions.

## AI Use

GitHub Copilot was used to help inspect the starter project, implement and refine the agent and tests, and draft documentation. The code was reviewed and locally tested. Refund eligibility, approval, and execution remain under Python control.
