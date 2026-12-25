# Architecture

## Request flow

```mermaid
sequenceDiagram
    participant C as Client
    participant P as Proxy
    participant R as Redis
    participant U as LLM API
    C->>P: POST /v1/chat/completions
    P->>P: Validate, scan every string, assign placeholders
    P->>R: SET pii:{request_id} map EX ttl
    P->>U: Redacted payload
    U-->>P: Reply or stream with placeholders
    P->>R: GETDEL pii:{request_id}
    P-->>C: Reply with originals restored
    P->>P: Log counts and timings only
```

Any failure before the upstream call returns an error and forwards nothing.

## HTTP contract

| Route | Behaviour |
|---|---|
| `POST /v1/chat/completions` | OpenAI-compatible, with `stream` true or false. Adds an `x-pii-shield-request-id` response header. |
| `GET /healthz` | 200 when Redis answers, otherwise 503. |

Errors use one shape and never include input text: `{"error": {"code": "...", "message": "..."}}`.

| Status | Code | Cause |
|---|---|---|
| 413 | `body_too_large` | Body is over `MAX_BODY_BYTES` |
| 422 | `invalid_request` | Not valid JSON, or required fields are missing |
| 422 | `unsupported_content` | Image, audio or file content, which cannot be scanned |
| 500 | `internal_error` | Anything unexpected. The log records the error type only. |
| 503 | `redaction_unavailable` | The detector or Redis failed; nothing was forwarded |
| 503 | `vault_unavailable` | Redis failed while the reply was being restored |
| 502 | `upstream_error` | The LLM API could not be reached |
| 502 | `vault_expired` | The map expired before the reply arrived |
| 504 | `upstream_timeout` | The LLM API took too long |

Other upstream statuses are passed through. If a stream breaks after it has started, the last event carries the code `stream_interrupted`.

## Placeholders

The format is `<TYPE_n>`, for example `<AADHAAR_1>`. Within a request the same value always gets the same placeholder, numbered in order of appearance. Clients resend history on each turn, so numbering stays stable as a conversation grows. A number the user has already typed, such as `<PERSON_1>`, is skipped.

Originals come back as they were sent, with two exceptions that would otherwise garble or break a reply: escaped letters (`\u0938`) come back as letters, and a line break inside a number comes back as a space.

## Redis key schema

| Key | Type | Value | Lifetime |
|---|---|---|---|
| `pii:{request_id}` | string | JSON map of placeholder to original | `VAULT_TTL_SECONDS`; normally deleted as soon as the reply arrives |

`SET ... EX` writes the value and its expiry in one command, so no key can exist without a TTL. `GETDEL` reads and deletes in one command. Startup fails unless the TTL is longer than the upstream timeout.

**Why Redis when a local variable would do?** For a single request in one process, it would. Redis is a project requirement here, so it is configured to hold the data as briefly as possible.

## Streaming

A placeholder can be split across chunks (`<AADH`, then `AAR_1>`). Each text field of each choice has its own buffer. Text is held back only while it could still be the start of a placeholder issued for this request, and is flushed before the finish chunk.

## Matching

Patterns run on a plain view of the text, not the text itself. `fold` turns Devanagari digits into ASCII, drops invisible characters and decodes JSON and URL escapes, while keeping a map back to the original positions. The JSON key of a value also counts as a cue, so `{"aadhaar": "..."}` is treated like "aadhaar: ...".

## Finding names

Names have no checksum or fixed format, so three searches run and their results are combined:

1. **Language model.** spaCy's English model, through Presidio. Its guess is ignored when the word is a known ordinary Hinglish word, such as "shaadi", and not also a listed name.
2. **Name list.** Indian names, compared by sound, so that one entry covers Pooja, Puja and पूजा. Names that are also everyday words count only with a capital letter or beside another name.
3. **Setting.** Phrases ("mera naam"), titles, relations, greetings, signatures, table columns and JSON fields.

A name found in one message is then replaced everywhere in the request. When types overlap, numbers and addresses win over names, then the longer match wins.

## Load

Detection is CPU-bound and holds Python's interpreter lock, so it runs on one background thread and requests queue for it. The language model takes the strings of a request in batches, because one call per string made a request with thousands of short strings take nearly a minute. With several threads, throughput fell by more than half. To scale, run more proxy containers. Any of them can serve any request, because a request is handled from start to finish by one.
