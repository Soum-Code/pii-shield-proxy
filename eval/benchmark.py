"""Benchmark detection, leaks and latency against the running Compose stack.

Usage: python -m eval.benchmark
Writes eval/results/benchmark.json and benchmark.md. Exits 1 on any structured leak.
"""

import json
import os
import platform
import re
import statistics
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import httpx

from eval.scoring import TYPES, gold_spans, load, score
from pii_shield.config import Settings
from pii_shield.detector import Detector

HERE = Path(__file__).parent
PROXY = f"http://127.0.0.1:{os.environ.get('PROXY_PORT', '8000')}"
MOCK = "http://127.0.0.1:9000"
URL = "/v1/chat/completions"
ROUNDS = 1
CONCURRENCY = 8


def body(text: str) -> dict[str, Any]:
    return {"model": "mock", "messages": [{"role": "user", "content": text}]}


def percentiles(samples: list[float]) -> dict[str, float]:
    cuts = statistics.quantiles(samples, n=100)
    return {"p50": round(cuts[49], 1), "p95": round(cuts[94], 1), "p99": round(cuts[98], 1)}


def timed(client: httpx.Client, base: str, text: str) -> tuple[float, str]:
    started = time.perf_counter()
    response = client.post(base + URL, json=body(text))
    elapsed = (time.perf_counter() - started) * 1000
    response.raise_for_status()
    return elapsed, response.json()["choices"][0]["message"]["content"]


def compose(*args: str) -> str:
    result = subprocess.run(  # noqa: S603
        ["docker", "compose", *args],  # noqa: S607
        capture_output=True,
        encoding="utf-8",
        errors="replace",
        check=True,
        cwd=HERE.parent,
    )
    return result.stdout + result.stderr


def pieces(value: str) -> list[str]:
    """The value and its parts, such as each group of digits in an Aadhaar number."""
    return [value, *(part for part in re.split(r"[\s\-.@+()]+", value) if len(part) >= 3)]


def leaks(rows: list[dict[str, Any]], payloads: list[str]) -> dict[str, list[str]]:
    """Row IDs where all or part of a labelled value was sent upstream, by type.
    A part that also appears outside the labels does not count."""
    found: dict[str, list[str]] = {kind: [] for kind in TYPES}
    for row, payload in zip(rows, payloads, strict=True):
        sent = json.loads(payload[payload.index("} {") + 2 :])["messages"][0]["content"]
        unlabelled = row["text"]
        for _, start, end in gold_spans(row):
            unlabelled = unlabelled[:start] + "\0" * (end - start) + unlabelled[end:]
        for entity in row["entities"]:
            if any(p in sent and p not in unlabelled for p in pieces(entity["value"])):
                found[entity["type"]].append(row["id"])
    return {kind: sorted(set(ids)) for kind, ids in found.items()}


def logged_values(rows: list[dict[str, Any]], logs: str) -> dict[str, list[str]]:
    """Row IDs with a labelled value in the logs, by type."""
    return {
        kind: sorted(
            {
                r["id"]
                for r in rows
                for e in r["entities"]
                if e["type"] == kind and e["value"] in logs
            }
        )
        for kind in TYPES
    }


def measure_traffic(rows: list[dict[str, Any]]) -> dict[str, Any]:
    texts = [row["text"] for row in rows]
    with httpx.Client(timeout=30) as client:
        for text in texts[:10]:
            timed(client, PROXY, text)
            timed(client, MOCK, text)
        client.delete(f"{MOCK}/captured").raise_for_status()

        broken = [
            r["id"] for r in rows if timed(client, PROXY, r["text"])[1] != "You said: " + r["text"]
        ]
        captured = client.get(f"{MOCK}/captured").json()

        direct, proxied = [], []
        for _ in range(ROUNDS):
            for text in texts:
                direct.append(timed(client, MOCK, text)[0])
                proxied.append(timed(client, PROXY, text)[0])
        added = [p - d for p, d in zip(proxied, direct, strict=True)]

        started = time.perf_counter()
        with ThreadPoolExecutor(CONCURRENCY) as pool:
            loaded = [r[0] for r in pool.map(lambda t: timed(client, PROXY, t), texts * ROUNDS)]
        seconds = time.perf_counter() - started
    return {
        "replies_not_restored": broken,
        "upstream_leaks": leaks(rows, captured),
        "log_leaks": logged_values(rows, compose("logs", "--no-color", "proxy", "redis")),
        "redis_keys_left": int(compose("exec", "-T", "redis", "redis-cli", "dbsize").split()[-1]),
        "redis_files": compose("exec", "-T", "redis", "ls", "-A", "/data").split(),
        "latency_ms": {
            "requests": len(direct),
            "direct_to_mock": percentiles(direct),
            "through_proxy": percentiles(proxied),
            "added_by_proxy": percentiles(added),
            f"through_proxy_at_concurrency_{CONCURRENCY}": percentiles(loaded),
            "requests_per_second_at_that_concurrency": round(len(loaded) / seconds, 1),
        },
    }


def presidio_baseline() -> Any:
    """Presidio with its Indian recognizers switched on, and nothing else changed."""
    from presidio_analyzer import AnalyzerEngine
    from presidio_analyzer.predefined_recognizers import InAadhaarRecognizer, InPanRecognizer

    engine = AnalyzerEngine()
    engine.registry.add_recognizer(InAadhaarRecognizer())
    engine.registry.add_recognizer(InPanRecognizer())
    modules = {type(r).__module__ for r in engine.registry.recognizers}
    assert not any(m.startswith("pii_shield") for m in modules), "the baseline must be stock"
    names = {
        "IN_AADHAAR": "AADHAAR",
        "IN_PAN": "PAN",
        "PHONE_NUMBER": "PHONE",
        "EMAIL_ADDRESS": "EMAIL",
        "PERSON": "PERSON",
    }

    def detect(text: str) -> list[tuple[str, int, int]]:
        results = engine.analyze(text, "en", entities=list(names), score_threshold=0.4)
        return [(names[r.entity_type], r.start, r.end) for r in results]

    return detect


def report(results: dict[str, Any]) -> str:
    ours, stock = results["detection"], results["presidio_baseline"]
    latency = results["traffic"]["latency_ms"]
    lines = [
        "# Benchmark",
        "",
        f"Measured on {results['date']}, {results['machine']}. "
        f"{results['rows']} held-out prompts, all synthetic. The detector was not tuned on them.",
        "",
        "## Detection",
        "",
        "| Type | Labels | Precision | Recall | F1 | Fully hidden | Stock Presidio recall |",
        "|---|---|---|---|---|---|---|",
    ]
    for kind in TYPES:
        r = ours["types"][kind]
        lines.append(
            f"| {kind} | {r['labels']} | {r['precision']:.3f} | {r['recall']:.3f} | {r['f1']:.3f} "
            f"| {r['fully_hidden']:.3f} | {stock['types'][kind]['recall']:.3f} |"
        )
    lines += [
        "",
        "Names count as found on any overlap; other types only when fully covered. *Fully hidden* "
        "is the share of labels with no letter or digit left, whatever type they were given. "
        "Stock Presidio has no UPI recognizer.",
        "",
        f"Of {ours['negative_rows']} prompts with no PII, {ours['negative_rows_flagged']} had "
        "something redacted. The caller still gets the original text back.",
        "",
        "## Leaks",
        "",
        "Prompts with all or part of a value sent upstream, and raw values in logs. The tuning "
        'sets include one that counts titles such as "Mrs." as part of a name.',
        "",
        "| Type | Held-out set | Tuning sets | Logs |",
        "|---|---|---|---|",
    ]
    traffic = results["traffic"]
    for kind in TYPES:
        sent = traffic["upstream_leaks"][kind]
        blind = sum(row_id.startswith("n") for row_id in sent)
        logged = len(traffic["log_leaks"][kind])
        lines.append(f"| {kind} | {blind} | {len(sent) - blind} | {logged} |")
    lines += [
        "",
        f"Replies not restored exactly: {len(traffic['replies_not_restored'])}. "
        f"Redis keys left: {traffic['redis_keys_left']}. "
        f"Files written by Redis: {len(traffic['redis_files'])}.",
        "",
        "## Latency (ms)",
        "",
        "| | p50 | p95 | p99 |",
        "|---|---|---|---|",
    ]
    for name, value in latency.items():
        if isinstance(value, dict):
            cells = " | ".join(str(value[p]) for p in ("p50", "p95", "p99"))
            lines.append(f"| {name.replace('_', ' ')} | {cells} |")
    lines += [
        "",
        f"{latency['requests']} requests each way, one at a time, then {CONCURRENCY} at once: "
        f"{latency['requests_per_second_at_that_concurrency']} requests per second.",
        "",
        "Every miss and false alarm is listed in [benchmark.json](benchmark.json).",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    # The first two sets were later used to tune name detection, so accuracy is reported
    # on the third, which was not. Leaks are checked on all of them.
    rows = load(HERE / "heldout3.jsonl")
    tuning = load(HERE / "heldout.jsonl") + load(HERE / "heldout2.jsonl")
    traffic = measure_traffic(rows + tuning)
    detector = Detector(Settings().spacy_model)
    results = {
        "date": time.strftime("%Y-%m-%d"),
        "machine": f"{platform.system()} {platform.release()}, {platform.processor()}",
        "rows": len(rows),
        "detection": score(
            rows, lambda t: [(s.entity, s.start, s.end) for s in detector.detect(t)]
        ),
        "presidio_baseline": score(rows, presidio_baseline()),
        "traffic": traffic,
    }
    for noisy in ("misses", "false_alarms"):
        del results["presidio_baseline"][noisy]
    out = HERE / "results"
    out.mkdir(exist_ok=True)
    text = json.dumps(results, indent=2, ensure_ascii=False)
    (out / "benchmark.json").write_text(text + "\n", encoding="utf-8", newline="\n")
    (out / "benchmark.md").write_text(report(results), encoding="utf-8", newline="\n")
    print(report(results))

    structured = [k for k in TYPES if k != "PERSON"]
    leaked = {k: traffic["upstream_leaks"][k] for k in structured if traffic["upstream_leaks"][k]}
    logged = {k: ids for k, ids in traffic["log_leaks"].items() if ids}
    leftovers = ("redis_keys_left", "redis_files", "replies_not_restored")
    unclean = {name: traffic[name] for name in leftovers if traffic[name]}
    if leaked or logged or unclean:
        print(f"FAILED: upstream leaks {leaked}, log leaks {logged}, other {unclean}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
