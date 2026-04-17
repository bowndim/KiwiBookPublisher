# title_from_cover.py  –  ask Claude to read the book title from the cover image
#
# Requires:  pip install anthropic
#            ANTHROPIC_API_KEY set in environment (or config_local.py)

import base64
import re
from pathlib import Path

import anthropic


def extract_title(jpg_path: Path) -> str:
    """Send the cover JPEG to Claude and return the book title as plain text."""
    client = anthropic.Anthropic()   # reads ANTHROPIC_API_KEY from env

    image_data = base64.standard_b64encode(Path(jpg_path).read_bytes()).decode()

    response = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=128,
        messages=[{
            "role": "user",
            "content": [
                {
                    "type": "image",
                    "source": {
                        "type": "base64",
                        "media_type": "image/jpeg",
                        "data": image_data,
                    },
                },
                {
                    "type": "text",
                    "text": (
                        "This is the cover of a children's book. "
                        "What is the exact title? "
                        "Reply with only the title text, nothing else."
                    ),
                },
            ],
        }],
    )

    return next(b.text for b in response.content if b.type == "text").strip()


def title_to_stem(title: str) -> str:
    """Turn a book title into a safe filename stem, e.g. 'My Dogs' -> 'MyDogs'."""
    # strip punctuation, collapse spaces, CamelCase
    words = re.sub(r"[^\w\s]", "", title).split()
    return "".join(w.capitalize() for w in words) if words else "UnknownTitle"
