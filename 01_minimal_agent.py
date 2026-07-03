"""
Step 1 - The smallest possible research agent.

Goal of this step: see the agent loop with your own eyes. We give Claude one
built-in tool (WebSearch), ask a question, and watch it decide to search,
read the results, and answer. No custom code yet. This is the whole point of an
agent: it does not answer from memory, it goes and checks.

Run:
    python 01_minimal_agent.py
"""

import asyncio

from dotenv import load_dotenv
from claude_agent_sdk import (
    query,
    ClaudeAgentOptions,
    AssistantMessage,
    TextBlock,
)

load_dotenv()  # reads ANTHROPIC_API_KEY from your .env file


async def main():
    options = ClaudeAgentOptions(
        # A plain-language job description. This becomes the agent's system prompt.
        system_prompt=(
            "You are a research assistant. Use the WebSearch tool to find real, "
            "current sources before you answer. Never invent facts or URLs. "
            "If you are not sure, say so."
        ),
        # allowed_tools pre-approves these tools so the agent can use them
        # without stopping to ask for permission on every call.
        allowed_tools=["WebSearch"],
        # A safety rail: stop after this many back-and-forth turns so a confused
        # agent cannot loop forever.
        max_turns=6,
    )

    question = "What is the Claude Agent SDK and what is it used for?"

    # query() runs the agent loop and streams messages back as it works.
    async for message in query(prompt=question, options=options):
        if isinstance(message, AssistantMessage):
            for block in message.content:
                if isinstance(block, TextBlock):
                    print(block.text, end="", flush=True)
    print()


if __name__ == "__main__":
    asyncio.run(main())
