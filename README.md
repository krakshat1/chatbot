# AI Chatbot — ML-Powered, Embeddable Website Widget

A production-ready Django chatbot powered by **machine learning intent classification**. Train it on your own Q&A data, embed it on any website with a single `<script>` tag, and get instant AI-powered responses with confidence scoring.

---

## How It Works

```
User Message
     │
     ▼
Text Preprocessing
(lowercase → clean → tokenize → lemmatize)
     │
     ▼
TF-IDF Vectorizer  (bigrams, sublinear TF)
     │
     ▼
Logistic Regression Classifier
     │
     ├── Confidence ≥ 35% → Return matched response
     └── Confidence < 35% → Polite fallback
```

The model is trained on intents from `jsonfile.json`. Each intent has a **tag**, a list of **patterns** (training examples), and a list of **responses** (chosen randomly at inference time for variety).

**Why Logistic Regression over a neural network?**
For intent classification with <10,000 training examples, TF-IDF + LR consistently outperforms small neural networks. It trains in milliseconds, is fully interpretable, and gives calibrated probability scores (shown as confidence %). A neural network approach would require significantly more training data to generalize.

---

## Features

| Feature | Details |
|---|---|
| **ML intent classification** | TF-IDF + Logistic Regression, cross-validated accuracy reported at training |
| **REST API** | `POST /api/chat/` returns response, intent tag, and confidence score |
| **Embeddable widget** | Single `<script>` tag, works on any website, fully customizable |
| **Session memory** | Conversation history stored per session (last 10 turns) |
| **Hot retrain** | `POST /api/retrain/` retrains and hot-swaps the model without restart |
| **CORS enabled** | Widget can call the API from any external domain |
| **Admin training UI** | Add/edit/delete tree-based menu nodes from `/trained/` |
| **Custom intents** | Edit `jsonfile.json` to teach the bot your domain knowledge |

---

## Quickstart

```bash
# 1. Clone
git clone https://github.com/krakshat1/chatbot.git
cd chatbot

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure
cp .env.example .env
# Set SECRET_KEY in .env at minimum

# 4. Run migrations
python manage.py migrate

# 5. Train the ML model
python manage.py train_model
# Output: Intents: 15 | Patterns: 72 | CV Accuracy: 94.4% ± 3.2%

# 6. Create admin user
python manage.py createsuperuser

# 7. Start server
python manage.py runserver

# 8. Open the widget demo
# http://localhost:8000/widget-demo/
```

---

## Embedding the Widget

Add two lines to any HTML page — that's it.

```html
<!-- 1. Configure -->
<script>
  window.ChatbotConfig = {
    apiUrl:       'https://yoursite.com/api/chat/',
    botName:      'My Assistant',
    primaryColor: '#6366f1',
    welcomeMsg:   'Hi! How can I help you today?',
    position:     'right',  // or 'left'
  };
</script>

<!-- 2. Load widget -->
<script src="https://yoursite.com/static/widget/chatbot-widget.js"></script>
```

The widget is a self-contained IIFE — no jQuery, no external dependencies, no CSS conflicts with your site.

---

## Training Your Own Bot

Edit `jsonfile.json` to add your domain intents:

```json
{
  "intents": [
    {
      "tag": "pricing",
      "patterns": [
        "how much does it cost",
        "what are your prices",
        "do you have a free plan",
        "pricing"
      ],
      "responses": [
        "Our plans start at $9/month. Visit example.com/pricing for details!",
        "We offer a 14-day free trial. Check example.com/pricing for all plans."
      ]
    }
  ]
}
```

Then retrain:

```bash
python manage.py train_model
```

Or retrain via API (no restart needed):

```bash
curl -X POST http://localhost:8000/api/retrain/
```

---

## REST API Reference

### POST /api/chat/

Send a message and get an ML-powered response.

**Request:**
```json
{
  "message": "hello",
  "session_id": "user-abc123"
}
```

**Response:**
```json
{
  "response": "Hello! How can I help you today?",
  "intent": "greeting",
  "confidence": 0.9731,
  "matched": true,
  "session_id": "user-abc123"
}
```

### GET /api/history/\<session\_id\>/

Returns the last 10 turns of a conversation.

```json
{
  "session_id": "user-abc123",
  "history": [
    {"user": "hello", "bot": "Hello! How can I help you today?"},
    {"user": "what are your prices", "bot": "Our plans start at $9/month..."}
  ]
}
```

### POST /api/retrain/

Reloads `jsonfile.json`, retrains the model, and hot-swaps it in memory.

```json
{
  "status": "success",
  "num_intents": 15,
  "num_patterns": 72,
  "cv_accuracy": 0.9444
}
```

---

## Project Structure

```
chatbot/
├── chatbot_project/
│   ├── ml/
│   │   ├── preprocessor.py     # tokenize → lemmatize → clean
│   │   ├── trainer.py          # TF-IDF + LogisticRegression training
│   │   └── predictor.py        # inference with caching + fallback
│   ├── management/commands/
│   │   └── train_model.py      # python manage.py train_model
│   ├── views.py                # API + traditional tree chatbot views
│   ├── models.py               # Response model
│   └── urls2.py                # URL routing
├── trained/                    # Admin training interface (tree nodes)
├── project/                    # Django config
├── static/widget/
│   └── chatbot-widget.js       # Embeddable chat widget (vanilla JS)
├── templates/chatbot_project/
│   └── widget_demo.html        # Live demo page
├── jsonfile.json               # Intent training data — edit this
├── chatbot_model.pkl           # Trained model (auto-generated)
├── manage.py
├── requirements.txt
└── .env.example
```

---

## Configuration

| Variable | Default | Description |
|---|---|---|
| `SECRET_KEY` | — | Django secret key (required) |
| `DEBUG` | `True` | Set `False` in production |
| `DB_ENGINE` | — | Leave blank for SQLite; `django.db.backends.mysql` for MySQL |
| `DB_NAME` | `chatbot` | Database name (MySQL only) |
| `DB_USER` | — | DB username (MySQL only) |
| `DB_PASSWORD` | — | DB password (MySQL only) |
| `DB_HOST` | `localhost` | DB host (MySQL only) |

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Django 4.0 |
| ML | scikit-learn (TF-IDF + Logistic Regression) |
| NLP preprocessing | NLTK (tokenization, lemmatization) |
| Widget | Vanilla JavaScript (no dependencies) |
| CORS | django-cors-headers |
| Tree menus | django-mptt |
| Database | SQLite (dev) / MySQL (prod) |

---

## License

MIT
