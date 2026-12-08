from django.urls import path
from . import views

urlpatterns = [
    # Traditional tree chatbot
    path('', views.index, name='index'),
    path('home/', views.chatBot, name='chatBot'),
    path('question/', views.question, name='question'),
    path('interview/', views.interview, name='interview'),
    path('show_chatbot/<str:pk>/', views.show_chatbot, name='show_chatbot'),

    # ML-powered REST API
    path('api/chat/', views.api_chat, name='api_chat'),
    path('api/history/<str:session_id>/', views.api_history, name='api_history'),
    path('api/retrain/', views.api_retrain, name='api_retrain'),

    # Widget demo page
    path('widget-demo/', views.widget_demo, name='widget_demo'),
]
