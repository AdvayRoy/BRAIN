"""Opt-in neural region reranking. The only labels are fictional judgments shipped with the code."""

import json
from functools import lru_cache
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import MultiLabelBinarizer

TRAINING = Path(__file__).resolve().parents[1] / "fixtures" / "region-feedback.json"


@lru_cache(maxsize=1)
def train():
    examples, labels = zip(*json.loads(TRAINING.read_text()))
    vectorizer = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 4))
    targets = MultiLabelBinarizer()
    network = MLPClassifier(
        hidden_layer_sizes=(16,), activation="tanh", solver="lbfgs", alpha=0.3, max_iter=450, random_state=42
    )
    network.fit(vectorizer.fit_transform(examples), targets.fit_transform(labels))
    return vectorizer, targets.classes_, network


def predict(task):
    vectorizer, classes, network = train()
    query = vectorizer.transform([task])
    if not query.nnz:
        return {}
    predictions = network.predict_proba(query)[0]
    return {str(label): float(score) for label, score in zip(classes, predictions)}
