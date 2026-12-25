"""Check that a real LLM's replies come back with the originals restored.

Usage: python -m eval.real_llm_check MODEL
Needs the Compose stack running with UPSTREAM_BASE_URL set, and the API key in
OPENAI_API_KEY. All personal data below is made up. Sends 8 short requests, and exits 1
if a reply is missing an original or still has a placeholder.

It cannot see what the LLM received: eval.benchmark checks that against the mock.
"""

import json
import os
import re
import sys
from typing import Any

import httpx

PROXY = f"http://127.0.0.1:{os.environ.get('PROXY_PORT', '8000')}"

NAME, AADHAAR, PAN = "Priya Sharma", "2341 2341 2346", "ABCPE1234F"
PHONE, UPI, EMAIL = "98765 43210", "priya@okaxis", "priya.sharma@example.com"
RECORD = (
    f"Customer: {NAME}\nAadhaar: {AADHAAR}\nPAN: {PAN}\n"
    f"Phone: {PHONE}\nUPI: {UPI}\nEmail: {EMAIL}\n"
)
ALL = [NAME, AADHAAR, PAN, PHONE, UPI, EMAIL]

# Task, instruction, and the originals its reply must contain.
TASKS = [
    ("copy", "Repeat this record exactly.", ALL),
    ("json", "Convert this record to a JSON object. Reply with the JSON only.", ALL),
    ("table", "Put this record in a Markdown table with columns Field and Value.", ALL),
    (
        "email",
        "Write a two-line email to this customer, by name, confirming their PAN.",
        [NAME, PAN],
    ),
    (
        "hindi",
        "Write one Hindi sentence giving this customer's name and phone number.",
        [NAME, PHONE],
    ),
    ("summary", "In one sentence, say who this customer is and give their UPI ID.", [NAME, UPI]),
]

# A placeholder as issued, or reworded: <PERSON_1>, PERSON_1, [Person 1], &lt;PAN_1&gt;.
LEFTOVER = re.compile(r"\b(?:AADHAAR|PAN|PHONE|UPI|EMAIL|PERSON)[\s_\\-]*\d{1,2}\b", re.I)


def problems(reply: str, expected: list[str]) -> list[str]:
    """What went wrong in one reply. Empty if everything was restored."""
    missing = [f"missing {value}" for value in expected if value not in reply]
    return missing + [f"left as {match[0]}" for match in LEFTOVER.finditer(reply)]


def ask(client: httpx.Client, model: str, instruction: str, stream: bool) -> str:
    body = {
        "model": model,
        "messages": [{"role": "user", "content": f"{instruction}\n\n{RECORD}"}],
        "stream": stream,
    }
    response = client.post("/v1/chat/completions", json=body)
    if response.is_error:
        sys.exit(
            f"HTTP {response.status_code} from the proxy or the LLM API: {response.text[:500]}"
        )
    if not stream:
        return response.json()["choices"][0]["message"]["content"] or ""
    text = ""
    for line in response.text.split("\n"):
        if line.startswith("data: {"):
            chunk: dict[str, Any] = json.loads(line[6:])
            if "error" in chunk:
                sys.exit(f"The stream failed: {chunk['error']}")
            for choice in chunk.get("choices") or []:
                text += choice["delta"].get("content") or ""
    return text


def main() -> int:
    key = os.environ.get("OPENAI_API_KEY")
    if len(sys.argv) != 2 or not key:
        sys.exit("Set OPENAI_API_KEY, then run: python -m eval.real_llm_check MODEL")
    runs = [(*task, False) for task in TASKS] + [(*task, True) for task in TASKS[:2]]
    failed = 0
    headers = {"authorization": f"Bearer {key}"}
    with httpx.Client(base_url=PROXY, headers=headers, timeout=90) as client:
        for name, instruction, expected, stream in runs:
            reply = ask(client, sys.argv[1], instruction, stream)
            found = problems(reply, expected)
            failed += bool(found)
            label = f"{name} (streamed)" if stream else name
            print(f"{'FAIL' if found else 'ok  '} {label}")
            if found:
                print(f"     {'; '.join(found)}\n     Reply: {reply!r}")
    print(f"\n{len(runs) - failed} of {len(runs)} replies fully restored.")
    return 1 if failed else 0


if __name__ == "__main__":
    # Windows consoles may not be UTF-8, and replies can be in Hindi.
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    sys.exit(main())
