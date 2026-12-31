# Kaveri Bank message routing

Routes each customer message to one of 77 intents and sends the ones it is unsure about to a person. On the untouched test set it answers **84.1% of messages automatically, 97.8% of those correctly**, in about 3 ms a message on a laptop CPU.

```
pip install -r requirements.txt
python eval.py                    # trains, chooses settings on a dev split, scores the test set (about 3 minutes the first time, 1 after)
python triage.py "my card still hasn't arrived"
python triage.py --serve 8000     # POST {"text": "..."} to http://localhost:8000/classify
python -m pytest -q               # 7 tests
```
The embedding model (all-MiniLM-L6-v2 as ONNX, 90 MB) goes in `models/minilm/` (`model.onnx`, `tokenizer.json`), or set `LAB_MODELS` to its parent folder.

## Results (test set: 3,080 messages, 40 per intent)

| Model | Accuracy | 95% range | Macro F1 |
|---|---|---|---|
| TF-IDF + logistic regression (baseline) | 89.4% | 88.2–90.4% | 0.894 |
| **MiniLM vectors + logistic regression (shipped)** | **93.0%** | 92.0–93.8% | 0.929 |

| Routing at confidence 0.7 | |
|---|---|
| answered automatically | 84.1%, of which 97.8% right |
| sent to a person | 491 of 3,080 (15.9%) |
| wrong but confident | 58 |

Hardest intents: transfer_not_received_by_recipient (F1 0.776), balance_not_updated_after_bank_transfer (0.784), pending_transfer (0.817): transfers that look alike from the customer's side.

## Decisions

- **Sentence vectors + logistic regression**, not an LLM: 3.6 points better than the baseline, 3 ms a message, no API cost, and its probabilities give a usable confidence.
- **The threshold 0.7** is the lowest whose automatic answers were at least 97% right on the dev split. The bank should set this target; `choose(target=...)` changes it.
- **MiniLM, not bge-small**: bge scored 93.3% (+0.3 points, inside the 95% range) but takes twice as long to embed (8.0 against 3.9 ms a message) and is 133 MB against 90.
- **Settings chosen on a dev split** (10% of each intent in the training data). The test set is scored once, at the end.

## What didn't work

- A small LLM (Qwen3 0.6B) choosing from the classifier's top 5 for unsure messages: 39 of 60 right, the same as the classifier's first choice, and 0.38 s slower a message. Not shipped.

## Limitations

- The test set has 40 messages per intent; real traffic won't be balanced, so real accuracy depends on the mix.
- 6 test messages (0.2%) also appear in the training data. Too few to change the score.
- English only. The confidence is the model's own probability, checked on dev but not calibrated on real traffic.

## With more time

1. Score a larger LLM on the same 60 unsure messages; ship it only if it beats 39 of 60 at an acceptable cost.
2. Fine-tune the encoder on the training data, and compare on the same test set and dev-chosen settings.
3. Measure on a sample of real, unbalanced traffic, and let people's corrections become training data.

## Scope (four-hour time box)

In: data look, baseline, model, one-command eval, routing to people, tests, HTTP endpoint, the two side experiments. Cut: a Docker image, a web demo page, fine-tuning the encoder.

Data: Banking77 (PolyAI, CC BY 4.0); see `data/SOURCE.md`.
