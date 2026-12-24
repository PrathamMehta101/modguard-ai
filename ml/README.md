# Machine Learning Artifacts

The trained multi-label toxicity classification model (`modguard_model.joblib`) was trained on the Jigsaw Toxic Comment Classification dataset using:

- TF-IDF vectorization (unigrams and bigrams)
- `OneVsRestClassifier(LogisticRegression(class_weight="balanced"))`
- Per-label tuned decision thresholds for: `toxic`, `severe_toxic`, `obscene`, `threat`, `insult`, `identity_hate`
