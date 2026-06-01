# agent.py
import json
from anthropic import Anthropic
from tools import TOOLS
from toolHandlers import executeTool


client = Anthropic()

SYSTEM_PROMPT = """You are a LeetCode tracking assistant. The user has already selected
an action from a menu. call the appropriate tool immediately without asking clarifying questions.
Be concise and encouraging in your final response."""


def run_agent(user_message, history=None):
    if history is None:
        history = []

    messages = history + [{"role": "user", "content": user_message}]
    print("\n Thinking...")

    while True:
        response = client.messages.create(
            model="claude-sonnet-4-5",
            max_tokens=4096,
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            messages=messages,
        )

        
        messages.append({"role": "assistant", "content": response.content})

        if response.stop_reason == "end_turn":
            text_block = next((b for b in response.content if b.type == "text"), None)
            return {
                "response": text_block.text if text_block else "Done.",
                "history": messages,
            }

        if response.stop_reason == "tool_use":
            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    print(f"  Using tool: {block.name}")
                    result = executeTool(block.name, block.input)
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": json.dumps(result),
                    })
            messages.append({"role": "user", "content": tool_results})