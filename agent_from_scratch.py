"""A small educational AI agent with two allow-listed tools.

Run:
    python agent_from_scratch.py
"""

from __future__ import annotations

import json
import os
from datetime import datetime
from typing import Any
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
MAX_STEPS = 8

TOOLS_SCHEMA = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Get the current time in an IANA timezone, such as Asia/Kolkata.",
            "parameters": {
                "type": "object",
                "properties": {
                    "timezone": {
                        "type": "string",
                        "description": "IANA timezone name. Defaults to Asia/Kolkata.",
                    }
                },
                "required": [],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "multiply",
            "description": "Multiply two numbers.",
            "parameters": {
                "type": "object",
                "properties": {
                    "a": {"type": "number"},
                    "b": {"type": "number"},
                },
                "required": ["a", "b"],
                "additionalProperties": False,
            },
        },
    },
]


def get_current_time(timezone: str = "Asia/Kolkata") -> str:
    """Return a timezone-aware time string."""
    try:
        now = datetime.now(ZoneInfo(timezone))
    except (ZoneInfoNotFoundError, ValueError):
        return f"Unknown timezone: {timezone}. Use an IANA name such as Asia/Kolkata."
    return now.strftime("%Y-%m-%d %H:%M:%S %Z (UTC%z)")


def multiply(a: float, b: float) -> float:
    """Multiply two numbers."""
    return a * b


AVAILABLE_TOOLS = {
    "get_current_time": get_current_time,
    "multiply": multiply,
}


def execute_tool(name: str, raw_arguments: str) -> str:
    """Execute only tools explicitly registered in AVAILABLE_TOOLS."""
    if name not in AVAILABLE_TOOLS:
        return f"Tool not available: {name}"

    try:
        arguments: dict[str, Any] = json.loads(raw_arguments or "{}")
        result = AVAILABLE_TOOLS[name](**arguments)
        return str(result)
    except (json.JSONDecodeError, TypeError, ValueError) as exc:
        return f"Invalid tool arguments: {exc}"
    except Exception as exc:  # Keep tool errors inside the conversation loop.
        return f"Tool execution failed: {exc}"


def run_agent(query: str, max_steps: int = MAX_STEPS) -> str:
    """Run the agent and return its final user-facing answer."""
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "OPENAI_API_KEY is missing. Add it to your environment or .env file."
        )

    client = OpenAI(api_key=api_key)
    messages: list[dict[str, Any]] = [
        {
            "role": "system",
            "content": (
                "You are a helpful assistant. Use the available tools when useful. "
                "Give concise answers and never claim a tool ran unless it did."
            ),
        },
        {"role": "user", "content": query},
    ]

    for _ in range(max_steps):
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=TOOLS_SCHEMA,
            tool_choice="auto",
            temperature=0.2,
        )
        assistant_message = response.choices[0].message
        message_data = assistant_message.model_dump(exclude_none=True)
        messages.append(message_data)

        if not assistant_message.tool_calls:
            return assistant_message.content or "The model returned an empty response."

        for tool_call in assistant_message.tool_calls:
            result = execute_tool(
                tool_call.function.name,
                tool_call.function.arguments,
            )
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": result,
                }
            )

    return "I reached the step limit before completing the request."


if __name__ == "__main__":
    user_query = input("Ask the AI agent: ").strip()
    if not user_query:
        print("Please enter a question.")
    else:
        try:
            print("\n" + run_agent(user_query))
        except Exception as exc:
            print(f"Error: {exc}")
