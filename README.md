# AI Agent — Python Tool-Calling Demo

A small educational AI agent built with Python and the OpenAI API. It demonstrates a simple tool-calling loop with two allow-listed tools:

- **Current time** — returns the time for an IANA timezone (defaults to `Asia/Kolkata`).
- **Multiply** — multiplies two numbers.

This is a learning project, not a production autonomous agent.

## Features

- OpenAI Chat Completions tool calling
- Small, explicit tool allow-list
- Environment-based API key configuration
- Timezone-aware date and time
- Basic input and tool error handling
- Configurable model through an environment variable

## Requirements

- Python 3.10+
- An OpenAI API key
- Internet connection

## Setup

1. Clone the repository:

   ```bash
   git clone https://github.com/kapil7820042/AI-AGENT.git
   cd AI-AGENT
   ```

2. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   ```

   Windows:

   ```powershell
   .venv\Scripts\Activate.ps1
   ```

   macOS / Linux:

   ```bash
   source .venv/bin/activate
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Create a `.env` file based on `.env.example` and add your API key:

   ```env
   OPENAI_API_KEY=your_api_key_here
   OPENAI_MODEL=gpt-4o-mini
   ```

5. Start the agent:

   ```bash
   python agent_from_scratch.py
   ```

## Example prompts

- `What time is it in Asia/Kolkata?`
- `What is 17.8 multiplied by 42.1?`

## Project structure

```text
AI-AGENT/
├── agent_from_scratch.py  # Agent and tool implementations
├── requirements.txt       # Python dependencies
├── .env.example           # Environment variable template
├── .gitignore
└── README.md
```

## Security notes

- Never commit your real `.env` file or API key.
- Rotate an API key immediately if it is accidentally exposed.
- The agent can call only the tools registered in `AVAILABLE_TOOLS`.
- Review and test changes before using this as the basis for a larger application.

## Learning roadmap

1. Add unit tests for each tool.
2. Add structured logging and clearer error messages.
3. Add more tools only when their inputs and permissions are well defined.
4. Build a small user interface after the command-line version is stable.

## Author

**Kapil Khokhar** — learning Python, AI, and practical software development.

[GitHub profile](https://github.com/kapil7820042)
