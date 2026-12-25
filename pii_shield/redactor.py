"""Replace PII in a JSON payload with placeholders, and put it back in replies."""

import json
import re
import unicodedata
from collections import Counter
from typing import Any, Protocol

from pii_shield.detector import Detector

PLACEHOLDER = re.compile(r"<([A-Z]+)_(\d+)>")

# Values here are identifiers or enums, so the name model is skipped for them.
IDENTIFIER_KEYS = {"model", "role", "type", "id", "tool_call_id", "object", "format"}

# A dict with one of these keys describes a function, so its "name" is not a person.
FUNCTION_KEYS = {"arguments", "parameters", "schema", "tool_call_id"}
FUNCTION_PARENTS = {"function", "json_schema", "tool_choice", "function_call"}

# Free text, where the key says nothing about the value.
PROSE_KEYS = {"content", "text", "arguments"}

# Settings that must stay numbers.
NUMERIC_KEYS = {"seed", "minimum", "maximum"}

# Reply fields that arrive in fragments when streaming.
FRAGMENTED_KEYS = {
    "content",
    "text",
    "refusal",
    "reasoning",
    "reasoning_content",
    "arguments",
    "input",
}

MIN_ID_DIGITS = 10


class Rewriter(Protocol):
    def __call__(self, text: str, names: bool = True, label: str = "") -> str: ...


def _label(key: str) -> str:
    """Turn a key such as `aadhaar_no` or `customerName` into words."""
    return "" if key in PROSE_KEYS else re.sub(r"_|(?<=[a-z])(?=[A-Z])", " ", key)


def _names_function(node: dict[str, Any], parent: str) -> bool:
    return (
        parent in FUNCTION_PARENTS
        or not FUNCTION_KEYS.isdisjoint(node)
        or node.get("role") in ("tool", "function")
    )


def _role_of(key: str, node: dict[str, Any]) -> str:
    """Treat custom tools and the older top-level `functions` list as functions."""
    custom = key == "custom" and node.get("type") == "custom"
    return "function" if custom or (key == "functions" and "messages" in node) else key


def _original(value: str) -> str:
    """The text to put back. Letters written as `\\u0938` are decoded, so that they read
    properly outside the JSON they came from. Line breaks inside a number become spaces,
    since they would break JSON written by the LLM."""

    def decoded(match: re.Match[str]) -> str:
        char = chr(int(match[1], 16))
        plain = unicodedata.category(char)[0] != "C" and char not in '"\\'
        return char if plain else match[0]

    return re.sub(r"[\r\n\t]+", " ", re.sub(r"\\{1,8}u([0-9a-fA-F]{4})", decoded, value))


def _walk(node: Any, rewrite: Rewriter, key: str = "", names: bool = True) -> Any:
    """Copy a JSON value, rewriting every string, object key and long integer."""
    if isinstance(node, str):
        if key == "arguments":
            return _walk_arguments(node, rewrite)
        return rewrite(node, names, _label(key) if names else "")
    if isinstance(node, dict):
        identifiers = IDENTIFIER_KEYS | ({"name"} if _names_function(node, key) else set())
        return {
            # One word could be a field name, so names are looked for only in longer keys.
            rewrite(name, names=" " in name): _walk(
                value, rewrite, _role_of(name, node), name not in identifiers
            )
            for name, value in node.items()
        }
    if isinstance(node, list):
        return [_walk(item, rewrite, key, names) for item in node]
    if isinstance(node, int | float) and not isinstance(node, bool) and key not in NUMERIC_KEYS:
        digits = str(int(node)) if abs(node) < 1e18 and node == int(node) else ""
        if len(digits) >= MIN_ID_DIGITS:
            rewritten = rewrite(digits, False, _label(key))
            return node if rewritten == digits else rewritten
    return node


def _walk_arguments(raw: str, rewrite: Rewriter) -> str:
    """Tool-call arguments are JSON inside a string. Decode them, so that a number
    replaced by a placeholder still leaves valid JSON."""
    try:
        parsed = json.loads(raw)
    except ValueError:
        return rewrite(raw)
    return json.dumps(_walk(parsed, rewrite), ensure_ascii=False)


def redact(payload: dict[str, Any], detector: Detector) -> tuple[dict[str, Any], dict[str, str]]:
    """Return the payload with PII replaced, and the placeholder-to-original map."""
    texts: dict[tuple[str, bool, str], None] = {}  # Used as an ordered set.
    reserved: set[str] = set()

    def scan(text: str, names: bool = True, label: str = "") -> str:
        if (text, names, label) not in texts:
            texts[text, names, label] = None
            reserved.update(match[0] for match in PLACEHOLDER.finditer(text))
        return text

    _walk(payload, scan)
    found = dict(zip(texts, detector.detect_all(list(texts)), strict=True))

    # A name found in one place may be missed in another, so look for it everywhere.
    known_names = {
        name
        for (text, _, _), spans in found.items()
        for span in spans
        if span.entity == "PERSON" and span.end - span.start >= 3
        for name in (text[span.start : span.end], _original(text[span.start : span.end]))
    }
    known = _any_of(known_names)
    # In keys and identifiers, only full names: one word could be a field name.
    known_full = _any_of({name for name in known_names if " " in name})

    tokens: dict[str, str] = {}
    counters: Counter[str] = Counter()

    def token_for(entity: str, raw: str) -> str:
        value = _original(raw)
        while value not in tokens:
            counters[entity] += 1
            token = f"<{entity}_{counters[entity]}>"
            if token not in reserved:
                tokens[value] = token
        return tokens[value]

    def replace(text: str, names: bool = True, label: str = "") -> str:
        pattern = known if names else known_full

        def plain(segment: str) -> str:
            if pattern is None:
                return segment
            return pattern.sub(lambda match: token_for("PERSON", match[0]), segment)

        parts: list[str] = []
        position = 0
        for span in found[text, names, label]:
            parts.append(plain(text[position : span.start]))
            parts.append(token_for(span.entity, text[span.start : span.end]))
            position = span.end
        parts.append(plain(text[position:]))
        return "".join(parts)

    redacted = _walk(payload, replace)
    for message in redacted.get("messages", []):
        if isinstance(message.get("name"), str):
            # The API rejects "<" and ">" in this field.
            message["name"] = message["name"].replace("<", "").replace(">", "")
    return redacted, {token: value for value, token in tokens.items()}


def _any_of(values: set[str]) -> re.Pattern[str] | None:
    if not values:
        return None
    longest_first = sorted(values, key=len, reverse=True)
    return re.compile(rf"(?<!\w)(?:{'|'.join(map(re.escape, longest_first))})(?!\w)")


def restore_text(text: str, mapping: dict[str, str], in_json: bool = False) -> str:
    """Put originals back. `in_json` escapes them for use inside a JSON string."""

    def original(match: re.Match[str]) -> str:
        value = mapping.get(match[0])
        if value is None:
            return match[0]
        return json.dumps(value, ensure_ascii=False)[1:-1] if in_json else value

    return PLACEHOLDER.sub(original, text)


def restore(node: Any, mapping: dict[str, str], key: str = "") -> Any:
    if isinstance(node, str):
        return restore_text(node, mapping, in_json=key == "arguments")
    if isinstance(node, dict):
        return {
            restore_text(name, mapping): restore(value, mapping, name)
            for name, value in node.items()
        }
    if isinstance(node, list):
        return [restore(item, mapping, key) for item in node]
    return node


type FieldPath = tuple[str | int, ...]


class StreamRestorer:
    """Restores placeholders in streamed chunks, even when split across chunks."""

    def __init__(self, mapping: dict[str, str]) -> None:
        self._mapping = mapping
        self._held: dict[int, dict[FieldPath, str]] = {}
        self._envelope: dict[str, Any] = {}

    def _split(self, text: str) -> tuple[str, str]:
        """Split off a tail that could still grow into an issued placeholder."""
        start = text.rfind("<")
        tail = text[start:]
        if start >= 0 and any(t != tail and t.startswith(tail) for t in self._mapping):
            return text[:start], tail
        return text, ""

    def _feed(self, choice: int, path: FieldPath, text: str) -> str:
        held = self._held.setdefault(choice, {})
        ready, tail = self._split(held.pop(path, "") + text)
        if tail:
            held[path] = tail
        return restore_text(ready, self._mapping, in_json=path[-1] == "arguments")

    def _delta(self, choice: int, node: Any, path: FieldPath = ()) -> Any:
        if isinstance(node, dict):
            return {
                key: self._feed(choice, (*path, key), value)
                if key in FRAGMENTED_KEYS and isinstance(value, str)
                else self._delta(choice, value, (*path, key))
                for key, value in node.items()
            }
        if isinstance(node, list):
            return [
                self._delta(choice, item, (*path, self._position(item, order)))
                for order, item in enumerate(node)
            ]
        return restore(node, self._mapping)

    @staticmethod
    def _position(item: Any, order: int) -> int:
        """Tool calls carry their own index, which can differ from the list order."""
        index = item.get("index") if isinstance(item, dict) else None
        return index if isinstance(index, int) else order

    def _flush(self, choice: int) -> list[dict[str, Any]]:
        """Release held text that turned out not to be a placeholder."""
        chunks = []
        for path, tail in self._held.pop(choice, {}).items():
            delta: Any = tail
            for step in reversed(path):
                delta = [{"index": step, **delta}] if isinstance(step, int) else {step: delta}
            choices = [{"index": choice, "delta": delta, "finish_reason": None}]
            chunks.append({**self._envelope, "choices": choices})
        return chunks

    def feed(self, chunk: dict[str, Any]) -> list[dict[str, Any]]:
        """Return the chunks to send for one upstream chunk."""
        choices = chunk.get("choices")
        if not isinstance(choices, list):
            return [restore(chunk, self._mapping)]
        self._envelope = {k: v for k, v in chunk.items() if k not in ("choices", "usage")}
        before: list[dict[str, Any]] = []
        restored = []
        for order, choice in enumerate(choices):
            index = self._position(choice, order)
            finished = isinstance(choice, dict) and bool(choice.get("finish_reason"))
            if not finished:
                restored.append(self._choice(index, choice))
                continue
            # The last chunk may carry text too, so add it before flushing.
            done = self._choice(index, choice)
            tails = self._flush(index)
            if tails:
                before.append({**self._envelope, "choices": [{**done, "finish_reason": None}]})
                before.extend(tails)
                done = {**done, "delta": {}}
            restored.append(done)
        return [*before, {**chunk, "choices": restored}]

    def _choice(self, index: int, choice: Any) -> Any:
        if not isinstance(choice, dict):
            return choice
        return {
            key: self._delta(index, value) if key == "delta" else restore(value, self._mapping)
            for key, value in choice.items()
        }

    def finish(self) -> list[dict[str, Any]]:
        """Flush everything, for a stream that ended without a finish reason."""
        return [chunk for choice in list(self._held) for chunk in self._flush(choice)]
