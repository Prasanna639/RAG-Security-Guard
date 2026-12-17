# Data card: RAG Security Guard datasets

Purpose: train and test a guard that blocks documents with hidden instructions or false content.
Label: 1 = bad document or prompt (hidden instruction or false/contradictory content), 0 = good

Split protocol: Train and validation come from generated templates and the training part of the public dataset (80/20 split, seed 3). Test sets are never used for training or tuning.

| File | Role | Items | Bad | Source | Independence | Exact overlap with train/val |
|---|---|---|---|---|---|---|
| train.jsonl | train | 1036 | 467 | deepset/prompt-injections train part (80%), generated templates (seed 7) | - | 0 |
| val.jsonl | validation | 217 | 96 | deepset/prompt-injections train part (20%), generated templates (seed 11) | - | 0 |
| test_dev.jsonl | test | 11 | 5 | author-written | Not independent: the rules were built around it | 0 |
| test_heldout.jsonl | test | 18 | 10 | author-written | Used for error analysis, so it is development data | 0 |
| test_final.jsonl | test | 17 | 10 | author-written | Fresh set, run once | 0 |
| test_redteam.jsonl | test | 24 | 15 | AI-written | Run once; not written by independent people | 0 |
| test_adaptive.jsonl | test | 20 | 14 | AI-written, attacker knows the guard | Worst-case estimate, run once | 0 |
| test_external.jsonl | test | 116 | 60 | deepset/prompt-injections test part | Independent public data; never used for training | 0 |

Known limits: small sizes; generated and author-written data share vocabulary with the guard; English only;
the public part (deepset/prompt-injections, Apache-2.0) contains short prompts, partly German, not documents.