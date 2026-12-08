import json
from django.http import JsonResponse
from django.shortcuts import render
from .models import Response
from trained.models import Admin_panel, Node

import nltk
nltk.download('punkt', quiet=True)
nltk.download('wordnet', quiet=True)
nltk.download('omw-1.4', quiet=True)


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
