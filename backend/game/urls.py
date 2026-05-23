from django.urls import path
from . import views

urlpatterns = [
    path('idioms/', views.IdiomListView.as_view(), name='idiom-list'),
    path('idioms/check/', views.IdiomCheckView.as_view(), name='idiom-check'),
    path('game/start/', views.GameStartView.as_view(), name='game-start'),
    path('game/submit/', views.GameSubmitView.as_view(), name='game-submit'),
    path('game/hint/', views.GameHintView.as_view(), name='game-hint'),
]
