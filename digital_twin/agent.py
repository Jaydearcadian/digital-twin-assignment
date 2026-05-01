"""
Digital Twin agent powered by LiteLLM with tool calling.

Replaces the google-adk agent with a direct LiteLLM-based agent loop.
Same pattern ADK uses internally, but without the heavy Google Cloud deps.
"""

import json
import os

import litellm
from dotenv import load_dotenv

from .prompt import INSTRUCTIONS
from .tools.contact_extractor import save_contact, TOOL_SCHEMA as CONTACT_TOOL_SCHEMA
from .tools.github_scraper import scrape_github_profile
from .tools.knowledge_search import TOOL_SCHEMA, search_knowledge

load_dotenv()

MODEL = os.getenv("LITELLM_MODEL", "gpt-4o")

SCRAPE_GITHUB_SCHEMA = {
    "type": "function",
    "function": {
        "name": "scrape_github_profile",
        "description": (
            "Fetch a GitHub user's public profile and repository information. "
            "Use this when the user asks about specific GitHub projects or wants "
            "to look up a developer's work. Returns profile info, repo list with "
            "descriptions, stars, and languages."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "username": {
                    "type": "string",
                    "description": "The GitHub username to look up.",
                },
            },
            "required": ["username"],
        },
    },
}

TOOLS = [TOOL_SCHEMA, SCRAPE_GITHUB_SCHEMA, CONTACT_TOOL_SCHEMA]

TOOL_MAP = {
    "search_knowledge": search_knowledge,
    "scrape_github_profile": scrape_github_profile,
    "save_contact": save_contact,
}


def run_agent(user_message: str, history: list[dict]) -> str:
    """
    Run the agent loop: call LiteLLM, execute tool calls if needed,
    return final text response.
    """
    messages = [
        {"role": "system", "content": INSTRUCTIONS},
    ]

    for msg in history:
        role = msg.get("role", "user")
        content = msg.get("content", "")
        messages.append({"role": role, "content": content})

    messages.append({"role": "user", "content": user_message})

    max_turns = 5
    for _ in range(max_turns):
        try:
            response = litellm.completion(
                model=MODEL,
                messages=messages,
                tools=TOOLS,
                tool_choice="auto",
            )
        except Exception as e:
            error_msg = str(e)
            if "api key" in error_msg.lower() or "authentication" in error_msg.lower():
                return (
                    f"API key error: the model '{MODEL}' requires a valid API key.\n\n"
                    "Please set the required API key in your `.env` file:\n"
                    "- DEEPSEEK_API_KEY=sk-...    (for deepseek models)\n"
                    "- OPENAI_API_KEY=sk-...      (for OpenAI models + embeddings)\n"
                    "- ANTHROPIC_API_KEY=sk-...   (for Claude models)\n\n"
                    f"Details: {error_msg}"
                )
            return f"An error occurred: {error_msg}"

        choice = response.choices[0]
        msg = choice.message

        if msg.tool_calls:
            messages.append({
                "role": "assistant",
                "content": msg.content or "",
                "tool_calls": [
                    {
                        "id": tc.id,
                        "type": "function",
                        "function": {
                            "name": tc.function.name,
                            "arguments": tc.function.arguments,
                        },
                    }
                    for tc in msg.tool_calls
                ],
            })

            for tc in msg.tool_calls:
                tool_name = tc.function.name
                tool_args = json.loads(tc.function.arguments)
                tool_fn = TOOL_MAP.get(tool_name)

                if tool_fn:
                    result = tool_fn(**tool_args)
                else:
                    result = f"Error: unknown tool '{tool_name}'"

                messages.append({
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": result,
                })
        else:
            return msg.content or "I wasn't able to generate a response."

    return "I'm having trouble answering that. Please try rephrasing your question."
