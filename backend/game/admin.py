from django.contrib import admin
from .models import Idiom, GameSession


@admin.register(Idiom)
class IdiomAdmin(admin.ModelAdmin):
    list_display = ['word', 'pinyin', 'first_char', 'last_char', 'first_pinyin', 'last_pinyin']
    search_fields = ['word', 'pinyin', 'first_char', 'last_char']
    list_filter = ['first_char', 'last_char']
    ordering = ['word']


@admin.register(GameSession)
class GameSessionAdmin(admin.ModelAdmin):
    list_display = ['session_id', 'current_idiom', 'score', 'created_at', 'updated_at']
    search_fields = ['session_id']
    list_filter = ['created_at']
    ordering = ['-updated_at']
