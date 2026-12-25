# Benchmark

Measured on 2026-12-25, Windows 11, AMD64 Family 25 Model 117 Stepping 2, AuthenticAMD. 220 held-out prompts, all synthetic. The detector was not tuned on them.

## Detection

| Type | Labels | Precision | Recall | F1 | Fully hidden | Stock Presidio recall |
|---|---|---|---|---|---|---|
| AADHAAR | 13 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| PAN | 14 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| PHONE | 15 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| UPI | 13 | 1.000 | 1.000 | 1.000 | 1.000 | 0.000 |
| EMAIL | 14 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| PERSON | 182 | 0.701 | 0.929 | 0.799 | 0.868 | 0.709 |

Names count as found on any overlap; other types only when fully covered. *Fully hidden* is the share of labels with no letter or digit left, whatever type they were given. Stock Presidio has no UPI recognizer.

Of 62 prompts with no PII, 23 had something redacted. The caller still gets the original text back.

## Leaks

Prompts with all or part of a value sent upstream, and raw values in logs. The tuning set also counts titles such as "Mrs." as part of a name.

| Type | Held-out set | Tuning set | Logs |
|---|---|---|---|
| AADHAAR | 0 | 0 | 0 |
| PAN | 0 | 0 | 0 |
| PHONE | 0 | 0 | 0 |
| UPI | 0 | 0 | 0 |
| EMAIL | 0 | 0 | 0 |
| PERSON | 22 | 4 | 0 |

Replies not restored exactly: 0. Redis keys left: 0. Files written by Redis: 0.

## Latency (ms)

| | p50 | p95 | p99 |
|---|---|---|---|
| direct to mock | 3.6 | 7.1 | 13.2 |
| through proxy | 25.5 | 41.1 | 59.4 |
| added by proxy | 21.4 | 35.8 | 49.1 |
| through proxy at concurrency 8 | 191.7 | 262.0 | 330.9 |

440 requests each way, one at a time, then 8 at once: 40.3 requests per second.

Every miss and false alarm is listed in [benchmark.json](benchmark.json).
