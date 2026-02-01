# AI-AGENT
Simple ReAct-style AI agent built from scratch using OpenAI function calling (sabse clean aur exact) Educational Python AI agent with ReAct loop + demo tools (time &amp; calculator) (learning wala feel deta hai, portfolio ke liye accha) Basic autonomous AI agent in Python using OpenAI tools and thought-action loop
# agent_from_scratch.py
import os
import json
from openai import OpenAI
from datetime import datetime

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# ------------------ Tools ------------------
def get_current_time(city: str = "current") -> str:
    """Returns current time in a city or 'now'"""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S IST")
    return f"Current time: {now} (timezone aware)"

def multiply(a: float, b: float) -> float:
    """Multiplies two numbers"""
    return a * b

tools = {
    "get_current_time": get_current_time,
    "multiply": multiply
}

# Tool schema for OpenAI function calling
tools_schema = [
    {
        "type": "function",
        "function": {
            "name": "get_current_time",
            "description": "Get current time anywhere or now",
            "parameters": {
                "type": "object",
                "properties": {"city": {"type": "string", "default": "current"}},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "multiply",
            "description": "Multiply two numbers",
            "parameters": {
                "type": "object",
                "properties": {
                    "a": {"type": "number"},
                    "b": {"type": "number"}
                },
                "required": ["a", "b"]
            }
        }
    }
]

SYSTEM_PROMPT = """You are a helpful reasoning agent.
Use this format for internal thinking:

Thought: [your step-by-step reasoning]
Action: [tool name]
Action Input: {"param": value}
OR
Final Answer: [the final answer to user]

You have these tools: get_current_time, multiply
Always think step-by-step before acting.
"""

def run_agent(query: str, max_steps=12):
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": query}
    ]

    for step in range(max_steps):
        print(f"\nStep {step+1}")
        response = client.chat.completions.create(
            model="gpt-4o-mini",  # or gpt-4o, claude-3-5-sonnet, etc.
            messages=messages,
            tools=tools_schema,
            tool_choice="auto",
            temperature=0.3
        )

        msg = response.choices[0].message
        messages.append(msg)

        if msg.tool_calls:
            for tool_call in msg.tool_calls:
                func_name = tool_call.function.name
                args = json.loads(tool_call.function.arguments)

                print(f"→ Calling {func_name}({args})")

                if func_name in tools:
                    result = tools[func_name](**args)
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "name": func_name,
                        "content": str(result)
                    })
                else:
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": "Tool not found"
                    })

        elif "Final Answer:" in msg.content:
            answer = msg.content.split("Final Answer:")[-1].strip()
            print("\nFinal Answer:", answer)
            return answer

        else:
            print("→", msg.content)

    print("→ Max steps reached. Last thought:", messages[-1].content)
    return None


if __name__ == "__main__":
    # Example queries to try:
    run_agent("What time is it in India right now?")
    # run_agent("What is 17.8 × 42.1?")
    # run_agent("What's the time now and then multiply 15 by 4?")
