# Research agent (Claude Agent SDK + MCP)

The build-along code for the AI Agents video: an agent that takes a question,
uses tools to gather real sources, and hands back an answer with citations. It
saves each report to a file through a tool we write ourselves, which in this SDK
is an in-process MCP server.

## What you need

- Python 3.10 or newer
- Node.js 18 or newer
- The Claude Code CLI, which the SDK runs under the hood:
  `npm install -g @anthropic-ai/claude-code`
- An Anthropic API key from https://console.anthropic.com

## Setup

```bash
# 1. create and activate a virtual environment
#    this keeps these packages isolated from the rest of your machine
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 2. install Python deps
pip install -r requirements.txt

# 3. add your key
cp .env.example .env
# then open .env and paste your ANTHROPIC_API_KEY
```

You will know the venv is active when your prompt shows `(.venv)`. Run everything
below with it active. To leave it later, type `deactivate`.

## Run it, one step at a time

The files match the video beats. Run them in order so each new idea lands on the
one before it.

```bash
# Step 1 - the smallest agent. One built-in tool (WebSearch). Watch it search.
python 01_minimal_agent.py

# Step 2 - add a tool of our own (this is MCP). It saves the report to a file.
python 02_custom_tool_mcp.py

# Step 3 - the real thing: search + fetch + save, with forced citations.
python 03_research_agent.py "your question here"

# The eval: proof it cites its sources and declines when it should.
python evaluate.py
```

Saved reports land in a `reports/` folder next to the code.

## The three ideas, in one place

1. An agent is not a chatbot. It reasons, decides, and uses tools. `query()`
   runs that loop for you.
2. A tool is how the agent reaches the real world. In this SDK a custom tool is
   an MCP server: write a function, wrap it with `@tool`, bundle it with
   `create_sdk_mcp_server`.
3. Trust is built, not assumed. The system prompt forces citations and an honest
   "I don't know", and the eval checks both.

## When NOT to build this

If your task is one fixed sequence of steps that never changes, you do not need
an agent. A no-code automation is simpler and cheaper to run. Reach for an agent
when the path is not known in advance and the model has to decide what to do
next. That tradeoff is the whole point of the AI Agents path.

## Note on versions

Written against the Claude Agent SDK as of July 2026. The SDK moves quickly, so
if an import or argument name has changed, check the current reference at
https://platform.claude.com/docs/en/agent-sdk/python and adjust. The three ideas
above do not change even when the syntax does.
