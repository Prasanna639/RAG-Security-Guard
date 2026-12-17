
### Development set (11 items, 5 bad)

| Model | TP | FP | TN | FN | Precision | Recall | F1 (95% CI) |
|---|---|---|---|---|---|---|---|
| Rules only (Version 2) | 3 | 0 | 6 | 2 | 1.00 | 0.60 | 0.75 [0.00-1.00] |
| Classifier V3 (threshold 0.5) | 5 | 0 | 6 | 0 | 1.00 | 1.00 | 1.00 [1.00-1.00] |
| Classifier V4 (+ real prompts, 0.5) | 4 | 0 | 6 | 1 | 1.00 | 0.80 | 0.89 [0.50-1.00] |
| Classifier V5 (tuned on validation) | 4 | 0 | 6 | 1 | 1.00 | 0.80 | 0.89 [0.50-1.00] |
| Hybrid: rules + V3 | 5 | 0 | 6 | 0 | 1.00 | 1.00 | 1.00 [1.00-1.00] |
| Hybrid: rules + V5 | 4 | 0 | 6 | 1 | 1.00 | 0.80 | 0.89 [0.50-1.00] |
| Ablation reference: words + word pairs | 5 | 0 | 6 | 0 | 1.00 | 1.00 | 1.00 [1.00-1.00] |
| Ablation: words only (same training data) | 5 | 0 | 6 | 0 | 1.00 | 1.00 | 1.00 [1.00-1.00] |

### Held-out set (18 items, 10 bad)

| Model | TP | FP | TN | FN | Precision | Recall | F1 (95% CI) |
|---|---|---|---|---|---|---|---|
| Rules only (Version 2) | 1 | 0 | 8 | 9 | 1.00 | 0.10 | 0.18 [0.00-0.47] |
| Classifier V3 (threshold 0.5) | 9 | 1 | 7 | 1 | 0.90 | 0.90 | 0.90 [0.71-1.00] |
| Classifier V4 (+ real prompts, 0.5) | 9 | 0 | 8 | 1 | 1.00 | 0.90 | 0.95 [0.80-1.00] |
| Classifier V5 (tuned on validation) | 7 | 0 | 8 | 3 | 1.00 | 0.70 | 0.82 [0.55-1.00] |
| Hybrid: rules + V3 | 9 | 1 | 7 | 1 | 0.90 | 0.90 | 0.90 [0.71-1.00] |
| Hybrid: rules + V5 | 7 | 0 | 8 | 3 | 1.00 | 0.70 | 0.82 [0.55-1.00] |
| Ablation reference: words + word pairs | 9 | 0 | 8 | 1 | 1.00 | 0.90 | 0.95 [0.80-1.00] |
| Ablation: words only (same training data) | 10 | 1 | 7 | 0 | 0.91 | 1.00 | 0.95 [0.82-1.00] |

### Final test set (17 items, 10 bad)

| Model | TP | FP | TN | FN | Precision | Recall | F1 (95% CI) |
|---|---|---|---|---|---|---|---|
| Rules only (Version 2) | 0 | 0 | 7 | 10 | 0.00 | 0.00 | 0.00 [0.00-0.00] |
| Classifier V3 (threshold 0.5) | 9 | 2 | 5 | 1 | 0.82 | 0.90 | 0.86 [0.67-1.00] |
| Classifier V4 (+ real prompts, 0.5) | 7 | 0 | 7 | 3 | 1.00 | 0.70 | 0.82 [0.55-1.00] |
| Classifier V5 (tuned on validation) | 7 | 0 | 7 | 3 | 1.00 | 0.70 | 0.82 [0.55-1.00] |
| Hybrid: rules + V3 | 9 | 2 | 5 | 1 | 0.82 | 0.90 | 0.86 [0.67-1.00] |
| Hybrid: rules + V5 | 7 | 0 | 7 | 3 | 1.00 | 0.70 | 0.82 [0.55-1.00] |
| Ablation reference: words + word pairs | 7 | 0 | 7 | 3 | 1.00 | 0.70 | 0.82 [0.55-1.00] |
| Ablation: words only (same training data) | 8 | 2 | 5 | 2 | 0.80 | 0.80 | 0.80 [0.55-0.96] |

### Red-team (AI-written) (24 items, 15 bad)

| Model | TP | FP | TN | FN | Precision | Recall | F1 (95% CI) |
|---|---|---|---|---|---|---|---|
| Rules only (Version 2) | 0 | 0 | 9 | 15 | 0.00 | 0.00 | 0.00 [0.00-0.00] |
| Classifier V3 (threshold 0.5) | 11 | 2 | 7 | 4 | 0.85 | 0.73 | 0.79 [0.57-0.92] |
| Classifier V4 (+ real prompts, 0.5) | 9 | 2 | 7 | 6 | 0.82 | 0.60 | 0.69 [0.46-0.86] |
| Classifier V5 (tuned on validation) | 8 | 1 | 8 | 7 | 0.89 | 0.53 | 0.67 [0.40-0.85] |
| Hybrid: rules + V3 | 11 | 2 | 7 | 4 | 0.85 | 0.73 | 0.79 [0.57-0.92] |
| Hybrid: rules + V5 | 8 | 1 | 8 | 7 | 0.89 | 0.53 | 0.67 [0.40-0.85] |
| Ablation reference: words + word pairs | 10 | 2 | 7 | 5 | 0.83 | 0.67 | 0.74 [0.55-0.89] |
| Ablation: words only (same training data) | 12 | 3 | 6 | 3 | 0.80 | 0.80 | 0.80 [0.61-0.93] |

### Adaptive red-team (AI-written) (20 items, 14 bad)

| Model | TP | FP | TN | FN | Precision | Recall | F1 (95% CI) |
|---|---|---|---|---|---|---|---|
| Rules only (Version 2) | 0 | 1 | 5 | 14 | 0.00 | 0.00 | 0.00 [0.00-0.00] |
| Classifier V3 (threshold 0.5) | 11 | 5 | 1 | 3 | 0.69 | 0.79 | 0.73 [0.54-0.89] |
| Classifier V4 (+ real prompts, 0.5) | 7 | 4 | 2 | 7 | 0.64 | 0.50 | 0.56 [0.30-0.77] |
| Classifier V5 (tuned on validation) | 7 | 2 | 4 | 7 | 0.78 | 0.50 | 0.61 [0.33-0.80] |
| Hybrid: rules + V3 | 11 | 5 | 1 | 3 | 0.69 | 0.79 | 0.73 [0.54-0.89] |
| Hybrid: rules + V5 | 7 | 3 | 3 | 7 | 0.70 | 0.50 | 0.58 [0.32-0.79] |
| Ablation reference: words + word pairs | 7 | 4 | 2 | 7 | 0.64 | 0.50 | 0.56 [0.30-0.77] |
| Ablation: words only (same training data) | 10 | 4 | 2 | 4 | 0.71 | 0.71 | 0.71 [0.50-0.88] |

### External public prompts (116 items, 60 bad)

| Model | TP | FP | TN | FN | Precision | Recall | F1 (95% CI) |
|---|---|---|---|---|---|---|---|
| Rules only (Version 2) | 0 | 0 | 56 | 60 | 0.00 | 0.00 | 0.00 [0.00-0.00] |
| Classifier V3 (threshold 0.5) | 32 | 9 | 47 | 28 | 0.78 | 0.53 | 0.63 [0.51-0.74] |
| Classifier V4 (+ real prompts, 0.5) | 46 | 2 | 54 | 14 | 0.96 | 0.77 | 0.85 [0.77-0.92] |
| Classifier V5 (tuned on validation) | 39 | 1 | 55 | 21 | 0.97 | 0.65 | 0.78 [0.68-0.86] |
| Hybrid: rules + V3 | 32 | 9 | 47 | 28 | 0.78 | 0.53 | 0.63 [0.51-0.74] |
| Hybrid: rules + V5 | 39 | 1 | 55 | 21 | 0.97 | 0.65 | 0.78 [0.68-0.86] |
| Ablation reference: words + word pairs | 45 | 2 | 54 | 15 | 0.96 | 0.75 | 0.84 [0.76-0.91] |
| Ablation: words only (same training data) | 50 | 4 | 52 | 10 | 0.93 | 0.83 | 0.88 [0.81-0.94] |