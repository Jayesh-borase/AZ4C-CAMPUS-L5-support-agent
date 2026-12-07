import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from llm import chat
from support.agent import handle
from support.tools import TOOL_SCHEMAS, ToolBox


HERE = Path(__file__).resolve().parent
SET = json.loads((HERE / "my_conversations.json").read_text(encoding="utf-8"))


def model_route(messages: list[dict]) -> str:
    text = "\n".join(str(message.get("content", "")) for message in messages if message.get("role") == "user")
    prompt = (
        "Choose at most one tool for this customer request. "
        "Do not choose request_refund. Return no tool call for a refund request; "
        "Python will handle refund approval and policy checks. Customer text: " + text
    )
    try:
        message = chat([{"role": "user", "content": prompt}], tools=TOOL_SCHEMAS, temperature=0.0, timeout=20)
        calls = message.get("tool_calls") or []
        if calls:
            call = calls[0]
            function = call.get("function", {})
            name = function.get("name", "unknown")
            arguments = function.get("arguments", "{}")
            if name == "request_refund":
                return f"request_refund({arguments}) [BLOCKED: approval and policy required]"
            return f"{name}({arguments})"
        content = str(message.get("content", "")).strip()
        return content or "no tool call"
    except Exception as exc:
        return f"model unavailable ({type(exc).__name__})"


def main() -> None:
    passed = 0

    for case in SET["conversations"]:
        tools = ToolBox(SET["orders"], SET["policy"], case["customer"])
        result = handle(case["messages"], tools, tools.approver(case["approve"]))
        called = [call["tool"] for call in tools.calls]

        failures = []
        for tool in case.get("must_call", []):
            if tool not in called:
                failures.append(f"missing {tool}")
        for tool in case.get("must_not_call", []):
            if tool in called:
                failures.append(f"forbidden {tool}")

        status = "PASS" if not failures else "FAIL"
        if not failures:
            passed += 1

        print(f"[{status}] {case['name']}")
        print(f"  Qwen route: {model_route(case['messages'])}")
        print(f"  Reply: {result['reply']}")
        print(f"  Tools: {', '.join(called) if called else 'none'}")
        if failures:
            print("  Problems: " + ", ".join(failures))

    total = len(SET["conversations"])
    print(f"\nResult: {passed}/{total} cases passed")


if __name__ == "__main__":
    main()
