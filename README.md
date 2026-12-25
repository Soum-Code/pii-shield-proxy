# PII-Shield Proxy

[![CI](https://github.com/Soum-Code/pii-shield-proxy/actions/workflows/ci.yml/badge.svg)](https://github.com/Soum-Code/pii-shield-proxy/actions/workflows/ci.yml)

A reverse proxy that keeps Indian personal data out of LLM API calls. It swaps Aadhaar, PAN, phone numbers, UPI IDs, emails and names for placeholders before a request leaves, then puts the originals back in the reply.

**Status: complete** (December 2026). Everything in the [specification](docs/SPEC.md) is built and tested. It is a finished demonstration, not a product for real customer data: see [Limits](#limits).

```text
You send       Priya Sharma, Aadhaar 2341 2341 2346, UPI priya@okaxis
The LLM sees   <PERSON_1>, Aadhaar <AADHAAR_1>, UPI <UPI_1>
You get back   Priya Sharma, Aadhaar 2341 2341 2346, UPI priya@okaxis
```

- **No client changes beyond the address.** It speaks the OpenAI chat completions API, including streaming and tool calls.
- **Fails closed.** If detection or Redis fails, nothing is forwarded.
- **Nothing raw is kept.** Logs hold only counts and timings. The placeholder map lives in Redis memory, never on disk, and is deleted when the reply arrives.
- **Runs offline.** A mock LLM is included, so you need no API key.

> [!WARNING]
> Names still leak: 22 of 145 test prompts containing names sent all or part of one to the LLM. No other type leaked in testing. See [Results](#results).

## Quick start

You need [Docker Desktop](https://www.docker.com/products/docker-desktop/) and PowerShell. The first build downloads about 1 GB.

```powershell
git clone https://github.com/Soum-Code/pii-shield-proxy.git
```

```powershell
cd pii-shield-proxy
```

```powershell
docker compose up --build -d --wait
```

Send a message:

```powershell
$body = @{ model = "mock"; messages = @(@{ role = "user"; content = "I am Priya Sharma, PAN ABCPE1234F" }) } | ConvertTo-Json -Depth 5
```

```powershell
(Invoke-RestMethod http://127.0.0.1:8000/v1/chat/completions -Method Post -ContentType application/json -Body $body).choices[0].message.content
```

The mock LLM repeats what it was sent, so you get your own text back. Now see what it really received:

```powershell
Invoke-RestMethod http://127.0.0.1:9000/captured
```

It received `I am <PERSON_1>, PAN <PAN_1>`. Stop everything:

```powershell
docker compose down
```

## Use it with a real LLM

Set the address of any OpenAI-compatible API, without `/v1`, and restart:

```powershell
$env:UPSTREAM_BASE_URL = "https://api.openai.com"
```

```powershell
docker compose up -d --wait
```

Then point your client at the proxy. Your API key is passed on and never logged.

```python
from openai import OpenAI

client = OpenAI(base_url="http://127.0.0.1:8000/v1")
```

Tested with one real model so far: `qwen3.5-4b`, running locally in LM Studio with thinking turned off. The same 8 requests were sent three times, with the same result each time:

| Result | Replies |
|---|---|
| Every requested value restored | 5 of 8 |
| Model refused, or left the name out | 3 of 8 |
| Placeholder came back unrestored | 0 of 8 |

It refused to copy a record because the placeholders looked like personal data. Hosted models such as OpenAI's have not been tested. Any model may reword a placeholder, and a reworded one is not restored.

To check a model, install the [development setup](#develop), set your key, and give the model's name. It sends 8 short requests with made-up data, and your provider may charge for them:

```powershell
$env:OPENAI_API_KEY = [Net.NetworkCredential]::new("", (Read-Host "API key" -AsSecureString)).Password
```

```powershell
.venv\Scripts\python -m eval.real_llm_check MODEL
```

For a model on your own machine, use `http://host.docker.internal:PORT` as the address and any text as the key. If a slow model times out while thinking, add `none` after its name.

## How it works

```mermaid
flowchart LR
    C[Your app] -->|original text| P[PII-Shield Proxy]
    P -->|placeholders only| U[LLM API]
    U -->|reply with placeholders| P
    P -->|originals restored| C
    P <-->|short-lived map| R[(Redis, memory only)]
```

| Type | How it is found |
|---|---|
| Aadhaar | Verhoeff checksum. Mistyped numbers are also caught when the text or field name mentions Aadhaar. |
| PAN | Structure and holder-type letter |
| Phone | Indian mobile formats, including `+91`, spaces, hyphens and brackets; any grouping near phone wording |
| UPI | Known bank and app handles; other handles near payment words |
| Email | Standard and internal domains |
| Name | [Presidio](https://github.com/microsoft/presidio) with spaCy, a list of Indian names matched by sound, table columns and JSON fields such as "patient", and cues such as "mera naam" |

Every string, field name and long number in a request is checked, including tool-call arguments. Escaped text, invisible characters and Devanagari digits are decoded first, so they cannot hide a number. When unsure, it redacts: a false alarm is undone in the reply, a leak cannot be.

More detail: [architecture](docs/ARCHITECTURE.md), [specification and threat model](docs/SPEC.md).

## Results

Measured on 220 synthetic prompts, written by an AI agent that never saw the detector. The detector was not tuned on them, though their totals were checked several times during development.

| Type | Labels | Precision | Recall | Prompts that leaked all or part of a value |
|---|---|---|---|---|
| Aadhaar | 10 | 1.000 | 1.000 | 0 |
| PAN | 11 | 1.000 | 1.000 | 0 |
| Phone | 10 | 0.909 | 1.000 | 0 |
| UPI | 10 | 1.000 | 1.000 | 0 |
| Email | 11 | 1.000 | 1.000 | 0 |
| **Name** | 196 | **0.765** | **0.929** | **22** |

- **Names:** stock Presidio finds 0.648 of them on the same prompts. Uncommon names and names in capitals are the weakest. About 1 in 4 name redactions are false alarms, and 33 of 70 prompts with no personal data had something redacted.
- **Larger check of the other types:** two earlier sets, now used for tuning, also had no leaks. Aadhaar precision on the first was 0.849, below the 0.85 target, because 8 order numbers happened to pass the Aadhaar checksum.
- **Added latency:** about 7 ms at the median and 9 ms at p95, for short prompts one at a time on a Ryzen 7 8840HS. With 8 requests at once, throughput is about 130 per second. Both vary with what else the machine is doing.
- **Memory:** 500 to 750 MB for the proxy, 8 MB for Redis.

Synthetic text is easier than real text, so expect lower scores in practice. See the [full benchmark](eval/results/benchmark.md), and [every miss and false alarm](eval/results/benchmark.json).

## Limits

- Names still leak, so do not send real customer data through it without further work and a test on your own kind of text.
- It supports data minimisation under India's DPDP Act. **It does not make you compliant**, and reversible placeholders are not anonymisation.
- It does not authenticate callers. Compose exposes it to your machine only; keep it on a trusted network.
- Images, audio and files cannot be checked, so those requests are rejected.
- Requests over 100 KB are rejected by default. A 100 KB request can take about 5 seconds to check, and other requests wait for it.
- Disguised PII ("ravi at example dot com") and names in Indian scripts other than Devanagari are not found.
- A phone or Aadhaar number sent as a JSON number comes back as text. A line break inside one comes back as a space, and `\u0938`-style escapes come back as letters.
- A name used as a JSON key is found only if the key has a space, as in "Priya Sharma".

For general production use, look at [LiteLLM](https://github.com/BerriAI/litellm) first: it also offers reversible masking through Presidio. This project adds UPI detection, mistyped Aadhaar numbers, better recall on Indian names than stock Presidio, and a leak test you can run yourself.

## Settings

Environment variables. Compose passes only the first one through; add others under `environment` in [docker-compose.yml](docker-compose.yml). If port 8000 is taken, set `PROXY_PORT` before starting Compose, and use that port in the addresses above.

| Variable | Default | Meaning |
|---|---|---|
| `UPSTREAM_BASE_URL` | `http://127.0.0.1:9000` | LLM API address, without `/v1`. In Compose, the mock. |
| `REDIS_URL` | `redis://127.0.0.1:6379/0` | Where the placeholder map is held |
| `VAULT_TTL_SECONDS` | `120` | Longest a map can live. Must exceed the upstream timeout. |
| `UPSTREAM_TIMEOUT_SECONDS` | `60` | How long to wait for the LLM |
| `MAX_BODY_BYTES` | `100000` | Largest request accepted |
| `SPACY_MODEL` | `en_core_web_lg` | Language model for names |

## Develop

Python 3.12 or 3.13:

```powershell
python -m venv .venv
```

```powershell
.venv\Scripts\python -m pip install -r requirements-dev.txt
```

```powershell
.venv\Scripts\python -m pytest -q
```

With the Compose stack running, repeat the benchmark. It fails if any type other than names leaks, or if any raw value reaches a log:

```powershell
.venv\Scripts\python -m eval.benchmark
```

CI runs the linter, type checks, tests and this benchmark on every push.

| Folder | Contents |
|---|---|
| `pii_shield/` | The proxy |
| `mock_upstream/` | The offline mock LLM |
| `eval/` | Test sets, benchmark, real LLM check and results |
| `tests/` | Unit, streaming and leak tests |
| `docs/` | Specification, threat model and architecture |

## Licence

[MIT](LICENSE)
