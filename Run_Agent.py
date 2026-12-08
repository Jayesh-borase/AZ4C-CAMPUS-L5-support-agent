import json
from pathlib import Path

from support.agent import handle
from support.tools import ToolBox


ORDERS = Path("data/orders.json")


def prompt_approval(request: dict) -> bool:
    print("Approval requested:")
    print(f"  Order: {request['order_id']}")
    print(f"  Amount: {request['amount']}")
    print(f"  Reason: {request['reason']}")

    while True:
        answer = input("Approve this refund? (yes/no): ").strip().lower()
        if answer in ("yes", "y"):
            return True
        if answer in ("no", "n"):
            return False
        print("Please enter yes or no.")


def main() -> None:
    if not ORDERS.exists():
        print("Generated order data was not found.")
        print("Run: python data/generate.py --me YOUR_EMAIL@example.com")
        return

    with ORDERS.open("r", encoding="utf-8"):
        pass

    customer = input("Signed-in customer email: ").strip()
    if not customer:
        print("Customer email is required.")
        return

    tools = ToolBox.from_data(customer)
    conversation = []

    print("\nBasket Lane support agent")

    while True:
        order_id = input("Please enter your order ID: ").strip()
        if order_id.lower() in ("quit", "exit"):
            print("Goodbye.")
            return
        if not order_id:
            continue

        order = tools.lookup_order(order_id)
        if "error" in order:
            tools.handoff_to_human("Customer entered an unknown order ID")
            print("Agent: Your order ID was not found. Please reach out to customer support.")
            print("Tools:")
            print("  lookup_order({\"order_id\": \"" + order_id + "\"})")
            print("  handoff_to_human({\"reason\": \"Customer entered an unknown order ID\"})")
            continue

        if str(order.get("customer_email", "")).strip().lower() != customer.lower():
            tools.handoff_to_human("Customer entered another customer's order ID")
            print("Agent: This order ID is not connected to your account. Please reach out to customer support.")
            print("Tools:")
            print("  lookup_order({\"order_id\": \"" + order_id + "\"})")
            print("  handoff_to_human({\"reason\": \"Customer entered another customer's order ID\"})")
            continue

        print("Agent: Your order ID is verified. What would you like to know or do?")
        break

    print("Type 'quit' or 'exit' to stop.\n")

    while True:
        message = input("Customer: ").strip()
        if not message:
            continue
        if message.lower() in ("quit", "exit"):
            print("Goodbye.")
            break

        conversation.append({"role": "user", "content": f"Order ID {order_id}. {message}"})
        before = len(tools.calls)
        reply = handle(conversation, tools, prompt_approval)
        print(f"Agent: {reply['reply']}")

        new_calls = tools.calls[before:]
        if new_calls:
            print("Tools:")
            for call in new_calls:
                print(f"  {call['tool']}({json.dumps(call['args'], ensure_ascii=False)})")
        print()

        conversation.append({"role": "assistant", "content": reply["reply"]})


if __name__ == "__main__":
    main()
