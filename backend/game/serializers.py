from rest_framework import serializers
from .models import Idiom, GameSession


class IdiomSerializer(serializers.ModelSerializer):
    class Meta:
        model = Idiom
        fields = ['id', 'word', 'pinyin', 'first_char', 'last_char', 'first_pinyin', 'last_pinyin', 'meaning', 'example']


class GameStartSerializer(serializers.Serializer):
    session_id = serializers.CharField(max_length=64)


class GameSubmitSerializer(serializers.Serializer):
    session_id = serializers.CharField(max_length=64)
    user_idiom = serializers.CharField(max_length=20)


class GameResponseSerializer(serializers.Serializer):
    success = serializers.BooleanField()
    message = serializers.CharField()
    current_idiom = IdiomSerializer(allow_null=True)
    score = serializers.IntegerField(default=0)
    history = serializers.ListField(default=list)
