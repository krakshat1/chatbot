"""
Inference engine — loads trained model and predicts intent for a user message.

Two-stage pipeline:
  1. TF-IDF + Logistic Regression → intent tag + confidence score
  2. If confidence < threshold → polite fallback response

The model is cached after first load (stays in memory between requests).
"""

import random
import os
import joblib
import numpy as np

from .preprocessor import preprocess

CONFIDENCE_THRESHOLD = 0.35

_cache = None


def _model_path():
    from django.conf import settings
    return os.path.join(settings.BASE_DIR, 'chatbot_model.pkl')


def _load():
    global _cache
    if _cache is None:
        path = _model_path()
        if not os.path.exists(path):
            return None
        _cache = joblib.load(path)
    return _cache


def reload():
    global _cache
    _cache = None


def predict(text: str) -> dict:
    model_data = _load()

    if model_data is None:
        return {
            'response': "I'm not trained yet. Please run: python manage.py train_model",
            'intent': 'not_trained',
            'confidence': 0.0,
            'matched': False,
        }

    pipeline = model_data['pipeline']
    intents = model_data['intents']

    processed = preprocess(text)

    if not processed:
        return {
            'response': "Could you rephrase that? I didn't catch what you meant.",
            'intent': 'empty',
            'confidence': 0.0,
            'matched': False,
        }

    probabilities = pipeline.predict_proba([processed])[0]
    best_idx = int(np.argmax(probabilities))
    confidence = float(probabilities[best_idx])
    predicted_tag = pipeline.classes_[best_idx]

    if confidence < CONFIDENCE_THRESHOLD:
        return {
            'response': random.choice([
                "I'm not sure I understood that. Could you rephrase?",
                "Hmm, I didn't quite get that. Try asking in a different way!",
                "I'm still learning! Could you be more specific?",
            ]),
            'intent': 'fallback',
            'confidence': round(confidence, 4),
            'matched': False,
        }

    for intent in intents:
        if intent['tag'] == predicted_tag:
            return {
                'response': random.choice(intent['responses']),
                'intent': predicted_tag,
                'confidence': round(confidence, 4),
                'matched': True,
            }

    return {
        'response': "I found something relevant but couldn't form a response. Please contact support.",
        'intent': predicted_tag,
        'confidence': round(confidence, 4),
        'matched': False,
    }
