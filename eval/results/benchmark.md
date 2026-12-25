# Benchmark

Measured on 2026-12-25, Windows 11, AMD64 Family 25 Model 117 Stepping 2, AuthenticAMD. 220 held-out prompts, all synthetic. The detector was not tuned on them.

## Detection

| Type | Labels | Precision | Recall | F1 | Fully hidden | Stock Presidio recall |
|---|---|---|---|---|---|---|
| AADHAAR | 10 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| PAN | 11 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| PHONE | 10 | 0.909 | 1.000 | 0.952 | 1.000 | 1.000 |
| UPI | 10 | 1.000 | 1.000 | 1.000 | 1.000 | 0.000 |
| EMAIL | 11 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| PERSON | 196 | 0.717 | 0.929 | 0.809 | 0.883 | 0.648 |

Names count as found on any overlap; other types only when fully covered. *Fully hidden* is the share of labels with no letter or digit left, whatever type they were given. Stock Presidio has no UPI recognizer.

Of 70 prompts with no PII, 37 had something redacted. The caller still gets the original text back.

## Leaks

Prompts with all or part of a value sent upstream, and raw values in logs. The tuning sets include one that counts titles such as "Mrs." as part of a name.

| Type | Held-out set | Tuning sets | Logs |
|---|---|---|---|
| AADHAAR | 0 | 0 | 0 |
| PAN | 0 | 0 | 0 |
| PHONE | 0 | 0 | 0 |
| UPI | 0 | 0 | 0 |
| EMAIL | 0 | 0 | 0 |
| PERSON | 23 | 5 | 0 |

Replies not restored exactly: 0. Redis keys left: 0. Files written by Redis: 0.

## Latency (ms)

| | p50 | p95 | p99 |
|---|---|---|---|
| direct to mock | 2.5 | 3.6 | 4.4 |
| through proxy | 14.9 | 20.1 | 23.7 |
| added by proxy | 12.5 | 17.2 | 20.3 |
| through proxy at concurrency 8 | 148.9 | 206.0 | 218.2 |

660 requests each way, one at a time, then 8 at once: 52.3 requests per second.

Every miss and false alarm is listed in [benchmark.json](benchmark.json).
