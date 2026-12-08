import json
import uuid
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from .models import Response
from trained.models import Admin_panel, Node

import nltk
nltk.download('punkt', quiet=True)
nltk.download('punkt_tab', quiet=True)
nltk.download('wordnet', quiet=True)
nltk.download('omw-1.4', quiet=True)


# ── Traditional tree-based chatbot (kept for backward compatibility) ───────────

def index(request):
    queryset = Admin_panel.objects.last()
    menu_details = Node.objects.filter(parent__isnull=True)
    me = []
    for menu in menu_details:
        me.append('welcome')
        me.append(menu.name)
    context = {
        'queryset': queryset,
        'menu_details': json.dumps(me),
    }
    return render(request, 'chatbot_project/index.html', context)


def chatBot(request):
    if request.method == 'POST':
        query = request.POST.get('my_variable', '').lower()
    else:
        query = request.GET.get('query', '').lower()

    try:
        parent = Node.objects.get(name=query)
        queryset = Node.objects.filter(parent__isnull=False, parent=parent)
        data = [node.name for node in queryset]
    except Node.DoesNotExist:
        data = ["Sorry, I didn't understand that. Please try again."]

    return JsonResponse({"Bot": data})


def question(request):
    if request.method == 'POST':
        tag = request.POST.get('tag', '')
        question_text = request.POST.get('question', '')
        answer = request.POST.get('answer', '')
        value = {
            "tag": tag,
            "patterns": [question_text],
            "responses": [answer],
        }
        filename = "jsonfile.json"
        with open(filename) as fp:
            list_obj = json.load(fp)
        list_obj['intents'].append(value)
        with open(filename, 'w') as fp:
            json.dump(list_obj, fp, indent=4, separators=(',', ': '))
    return render(request, 'chatbot_project/question.html')


def interview(request):
    return render(request, 'chatbot_project/interview2.html')


def show_chatbot(request, pk):
    if request.method == 'POST':
        query = request.POST.get('my_variable', '')
    else:
        query = request.GET.get('query', '')

    try:
        parent = Node.objects.get(name=pk)
        queryset = Node.objects.filter(parent__isnull=False, parent=parent)
        data = [node.name for node in queryset]
    except Node.DoesNotExist:
        data = []

    return JsonResponse({"Bot": data})


# ── ML-powered REST API ────────────────────────────────────────────────────────

@csrf_exempt
@require_http_methods(["POST", "OPTIONS"])
def api_chat(request):
    """
    ML-powered chat endpoint.

    Request:
        POST /api/chat/
        Content-Type: application/json
        {"message": "hello", "session_id": "optional-uuid"}

    Response:
        {
            "response": "Hello! How can I help you today?",
            "intent": "greeting",
            "confidence": 0.94,
            "matched": true,
            "session_id": "uuid"
        }
    """
    if request.method == 'OPTIONS':
        response = JsonResponse({})
        response['Access-Control-Allow-Origin'] = '*'
        response['Access-Control-Allow-Methods'] = 'POST, OPTIONS'
        response['Access-Control-Allow-Headers'] = 'Content-Type'
        return response

    try:
        body = json.loads(request.body)
    except (json.JSONDecodeError, ValueError):
        return JsonResponse({'error': 'Invalid JSON body'}, status=400)

    message = body.get('message', '').strip()
    session_id = body.get('session_id') or str(uuid.uuid4())

    if not message:
        return JsonResponse({'error': 'message field is required'}, status=400)

    if len(message) > 500:
        return JsonResponse({'error': 'message too long (max 500 chars)'}, status=400)

    # Retrieve conversation history from session
    if not request.session.session_key:
        request.session.create()
    history = request.session.get(f'history_{session_id}', [])

    from .ml.predictor import predict
    result = predict(message)

    # Update conversation history (keep last 10 turns)
    history.append({'user': message, 'bot': result['response']})
    history = history[-10:]
    request.session[f'history_{session_id}'] = history
    request.session.modified = True

    response_data = {
        'response': result['response'],
        'intent': result['intent'],
        'confidence': result['confidence'],
        'matched': result['matched'],
        'session_id': session_id,
    }

    response = JsonResponse(response_data)
    response['Access-Control-Allow-Origin'] = '*'
    return response


@csrf_exempt
@require_http_methods(["GET"])
def api_history(request, session_id):
    """Return conversation history for a session."""
    history = request.session.get(f'history_{session_id}', [])
    response = JsonResponse({'session_id': session_id, 'history': history})
    response['Access-Control-Allow-Origin'] = '*'
    return response


@csrf_exempt
@require_http_methods(["POST"])
def api_retrain(request):
    """
    Retrain the ML model from the current jsonfile.json.
    Should be protected by authentication in production.

    POST /api/retrain/
    """
    try:
        from .ml.trainer import train
        from .ml.predictor import reload
        result = train()
        reload()
        return JsonResponse({
            'status': 'success',
            'num_intents': result['num_intents'],
            'num_patterns': result['num_patterns'],
            'cv_accuracy': result['cv_accuracy'],
        })
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)


def widget_demo(request):
    """Demo page showing how to embed the chatbot widget."""
    return render(request, 'chatbot_project/widget_demo.html')
