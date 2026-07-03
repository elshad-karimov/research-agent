"""
Step 2 - Give the agent a tool of our own (this is MCP).

In this SDK, a custom tool IS an MCP server. We do not spin up a separate
process or write a protocol by hand. We write a normal Python function, wrap it
with @tool, and bundle it into an in-process MCP server with
create_sdk_mcp_server. That is the honest version of "the agent uses MCP":
MCP is just the standard way an agent reaches a tool. Here the tool saves the
final report to a file so the research does not vanish when the program ends.

Run:
    python 02_custom_tool_mcp.py
"""

import os
import asyncio

from dotenv import load_dotenv
from claude_agent_sdk import (
    query,
    tool,
    create_sdk_mcp_server,
    ClaudeAgentOptions,
    AssistantMessage,
    TextBlock,
)

load_dotenv()


# @tool(name, description, input_schema). The schema maps each argument name to
# its Python type. The description is not decoration: it is how the agent knows
# when to reach for this tool, so write it like an instruction.
@tool(
    "save_report",
    "Save a finished research report to a markdown file in the reports/ folder.",
    {"title": str, "content": str},
)
async def save_report(args):
    os.makedirs("reports", exist_ok=True)
    safe_name = args["title"].strip().replace(" ", "_").replace("/", "-")
    path = os.path.join("reports", f"{safe_name}.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write(args["content"])
    # A tool returns content blocks. The text goes back to the agent as the
    # result of the call, so it can confirm the save worked.
    return {"content": [{"type": "text", "text": f"Saved report to {path}"}]}


# Bundle our tool into an in-process MCP server.
research_server = create_sdk_mcp_server(
    name="research",
    version="1.0.0",
    tools=[save_report],
)


async def main():
    options = ClaudeAgentOptions(
        system_prompt=(
            "You are a research assistant. Use WebSearch to find real sources, "
            "then write a short report. When the report is done, call "
            "save_report once with a short title and the full report text. "
            "Never invent facts or URLs."
        ),
        # Register the MCP server under a key...
        mcp_servers={"research": research_server},
        # ...and allow both the built-in WebSearch and our custom tool. Custom
        # tools are named mcp__<server-key>__<tool-name>.
        allowed_tools=["WebSearch", "mcp__research__save_report"],
        max_turns=10,
    )

    question = "What is Model Context Protocol (MCP) and why does it matter?"

    async for message in query(prompt=question, options=options):
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, TextBlock):
                    print(block.text, end="", flush=True)
    print()


if __name__ == "__main__":
    asyncio.run(main())
