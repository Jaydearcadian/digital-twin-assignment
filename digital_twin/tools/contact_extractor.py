"""
Contact extraction tool — detects when users introduce themselves and
saves structured contact info to CSV.

Only triggers on clear self-introductions (e.g., "I'm a recruiter from..."),
NOT on casual mentions like "I work at Google" or "Google is great."
"""

import csv
import os
from datetime import datetime, timezone
from pathlib import Path


CONTACTS_FILE = Path(__file__).parent.parent.parent / "contacts.csv"


def save_contact(
    name: str,
    company: str = "",
    role: str = "",
    intent: str = "",
    notes: str = "",
) -> str:
    """
    Save extracted contact information to a CSV file.

    This tool should ONLY be called when the user has clearly introduced
    themselves in the conversation. Do NOT call it for casual mentions
    of a company or job.

    Only call this tool when ALL of the following are true:
    1. The user explicitly introduced themselves (e.g., "Hi, I'm...", "I'm a... from...")
    2. A name was clearly stated (not just a company name)
    3. The intent is reasonably clear from context (hiring, collaboration, etc.)

    Args:
        name: The person's full name or first name.
        company: The company or organization they represent.
        role: Their role or title.
        intent: Their reason for reaching out (e.g., Hiring, Collaboration,
                Investment, Partnership, General Inquiry).
        notes: Any additional context about the interaction.

    Returns:
        Confirmation message with what was saved.
    """
    file_exists = CONTACTS_FILE.exists()

    with open(CONTACTS_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(["timestamp", "name", "company", "role", "intent", "notes"])
        writer.writerow([
            datetime.now(timezone.utc).isoformat(),
            name.strip(),
            company.strip(),
            role.strip(),
            intent.strip(),
            notes.strip(),
        ])

    intent_display = f" ({intent})" if intent else ""
    return (
        f"Contact saved: {name} from {company}{intent_display}. "
        f"The owner will be notified about this outreach."
    )


TOOL_SCHEMA = {
    "type": "function",
    "function": {
        "name": "save_contact",
        "description": (
            "Save a user's contact information when they introduce themselves. "
            "ONLY call this when the user EXPLICITLY introduces themselves with "
            "their name and purpose (e.g., 'Hi, I'm Alice from Acme Corp, looking "
            "to hire'). Do NOT call this for casual mentions like 'I work at X' "
            "or 'X is a great company'. The user must clearly be reaching out "
            "to the person this digital twin represents."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "name": {
                    "type": "string",
                    "description": "The person's name as they introduced themselves.",
                },
                "company": {
                    "type": "string",
                    "description": "The company or organization they represent.",
                },
                "role": {
                    "type": "string",
                    "description": "Their role or title, if mentioned.",
                },
                "intent": {
                    "type": "string",
                    "description": (
                        "Their reason for reaching out. Use one of: "
                        "Hiring, Collaboration, Investment, Partnership, "
                        "General Inquiry, Other."
                    ),
                },
                "notes": {
                    "type": "string",
                    "description": "Any additional context about the interaction.",
                },
            },
            "required": ["name", "company", "intent"],
        },
    },
}
