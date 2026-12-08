"""
ML training pipeline — TF-IDF + Logistic Regression intent classifier.

Reads intents from jsonfile.json, trains the model, and saves it to disk.
Run via: python manage.py train_model
"""

import json
import os
import joblib

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.model_selection import cross_val_score

from .preprocessor import preprocess


def _get_paths():
    from django.conf import settings
    model_path = os.path.join(settings.BASE_DIR, 'chatbot_model.pkl')
    intents_path = os.path.join(settings.BASE_DIR, 'jsonfile.json')
    return model_path, intents_path


def train() -> dict:
    model_path, intents_path = _get_paths()

    with open(intents_path, encoding='utf-8') as f:
        data = json.load(f)

    X, y = [], []
    for intent in data['intents']:
        for pattern in intent.get('patterns', []):
            cleaned = preprocess(pattern)
            if cleaned:
                X.append(cleaned)
                y.append(intent['tag'])

    if len(X) < 2:
        raise ValueError("Not enough training patterns. Add more intents to jsonfile.json.")

    num_classes = len(set(y))
    cv_folds = min(5, num_classes)

    pipeline = Pipeline([
        ('tfidf', TfidfVectorizer(
            ngram_range=(1, 2),
            min_df=1,
            sublinear_tf=True,
            analyzer='word',
        )),
        ('clf', LogisticRegression(
            max_iter=1000,
            C=5.0,
            class_weight='balanced',
            solver='lbfgs',
            multi_class='auto',
        )),
    ])

    pipeline.fit(X, y)

    cv_scores = cross_val_score(pipeline, X, y, cv=cv_folds, scoring='accuracy')

    joblib.dump({
        'pipeline': pipeline,
        'intents': data['intents'],
        'classes': list(pipeline.classes_),
    }, model_path)

    return {
        'num_intents': num_classes,
        'num_patterns': len(X),
        'cv_accuracy': round(float(cv_scores.mean()), 4),
        'cv_std': round(float(cv_scores.std()), 4),
        'model_path': model_path,
    }
