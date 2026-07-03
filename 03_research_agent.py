"""
Step 3 - The real research agent.

This is the version you ship. It pulls together the whole lesson:
  - WebSearch to find sources and WebFetch to read a page in depth
  - a custom save_report tool (our in-process MCP server) to persist the result
  - a system prompt that forces inline citations and an honest "I don't know"
  - visible tool activity so you can watch the agent reason, act, and check

Run:
    python 03_research_agent.py "your research question here"

If you do not pass a question, it uses a default one.
"""

import os
import sys
import asyncio

from dotenv import load_dotenv
from claude_agent_sdk import (
    query,
    tool,
    create_sdk_mcp_server,
    ClaudeAgentOptions,
    AssistantMessage,
    TextBlock,
    ToolUseBlock,
)

load_dotenv()


SYSTEM_PROMPT = """You are a careful research assistant. Answer the user's
question using current, real sources only.

How you work:
1. Use WebSearch to find relevant sources. Use WebFetch to read a page when you
   need detail beyond the search snippet.
2. Base every claim on what you actually found. Never invent facts, numbers, or
   URLs. If the sources do not answer the question, say so plainly and stop.
3. Cite as you go. Mark each key claim with a bracketed number like [1], and end
   the report with a numbered "Sources" list of title and URL.
4. When the report is ready, call save_report exactly once with a short title
   and the full markdown report.

Report shape: a two or three sentence direct answer first, then the supporting
detail, then the Sources list. Keep it tight. No hype."""


@tool(
    "save_report",
    "Save a finished, cited research report to a markdown file in reports/.",
    {"title": str, "content": str},
)
async def save_report(args):
    os.makedirs("reports", exist_ok=True)
    safe_name = args["title"].strip().replace(" ", "_").replace("/", "-")
    path = os.path.join("reports", f"{safe_name}.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write(args["content"])
    return {"content": [{"type": "text", "text": f"Saved report to {path}"}]}


research_server = create_sdk_mcp_server(
    name="research",
    version="1.0.0",
    tools=[save_report],
)


async def run_research(question: str):
    options = ClaudeAgentOptions(
        system_prompt=SYSTEM_PROMPT,
        mcp_servers={"research": research_server},
        allowed_tools=["WebSearch", "WebFetch", "mcp__research__save_report"],
        max_turns=16,
    )

    print(f"\nQuestion: {question}\n")
    print("Working (you will see the agent search, read, and save):\n")

    async for message in query(prompt=question, options=options):
        if isinstance(message, AssistantMessage):
            for block in message.content:
                # Show the agent's own words as it thinks out loud.
                if isinstance(block, TextBlock):
                    print(block.text, end="", flush=True)
                # Show each tool it reaches for, so the loop is visible.
                elif isinstance(block, ToolUseBlock):
                    print(f"\n  [tool] {block.name}", flush=True)
    print("\n\nDone. Check the reports/ folder for the saved report.\n")


if __name__ == "__main__":
    q = " ".join(sys.argv[1:]).strip() or (
        "What are the main tradeoffs between building an AI agent and building "
        "a no-code automation for a customer support use case in 2026?"
    )
    asyncio.run(run_research(q))
