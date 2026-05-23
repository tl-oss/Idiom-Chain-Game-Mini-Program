import random
import uuid
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Idiom, GameSession
from .serializers import (
    IdiomSerializer,
    GameStartSerializer,
    GameSubmitSerializer,
)
from pypinyin import lazy_pinyin


class IdiomListView(APIView):
    def get(self, request):
        idioms = Idiom.objects.all()[:100]
        serializer = IdiomSerializer(idioms, many=True)
        return Response(serializer.data)


class GameStartView(APIView):
    def post(self, request):
        serializer = GameStartSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {'success': False, 'message': '参数错误'},
                status=status.HTTP_400_BAD_REQUEST
            )

        session_id = serializer.validated_data.get('session_id') or str(uuid.uuid4())

        idioms = Idiom.objects.all()
        if not idioms.exists():
            return Response(
                {'success': False, 'message': '成语库为空，请先导入成语数据'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        start_idiom = random.choice(idioms)

        GameSession.objects.filter(session_id=session_id).delete()

        session = GameSession.objects.create(
            session_id=session_id,
            current_idiom=start_idiom,
            history=[{
                'idiom': start_idiom.word,
                'pinyin': start_idiom.pinyin,
                'meaning': start_idiom.meaning,
                'is_system': True
            }],
            score=0
        )

        return Response({
            'success': True,
            'message': '游戏开始',
            'session_id': session_id,
            'current_idiom': IdiomSerializer(start_idiom).data,
            'score': 0,
            'history': session.history
        })


class GameSubmitView(APIView):
    def post(self, request):
        serializer = GameSubmitSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {'success': False, 'message': '参数错误'},
                status=status.HTTP_400_BAD_REQUEST
            )

        session_id = serializer.validated_data['session_id']
        user_idiom = serializer.validated_data['user_idiom'].strip()

        try:
            session = GameSession.objects.get(session_id=session_id)
        except GameSession.DoesNotExist:
            return Response(
                {'success': False, 'message': '会话不存在，请重新开始游戏'},
                status=status.HTTP_404_NOT_FOUND
            )

        current_idiom = session.current_idiom

        if len(user_idiom) < 4:
            return Response({
                'success': False,
                'message': '成语至少需要4个字',
                'current_idiom': IdiomSerializer(current_idiom).data,
                'score': session.score,
                'history': session.history
            })

        idiom_obj = Idiom.objects.filter(word=user_idiom).first()
        if not idiom_obj:
            return Response({
                'success': False,
                'message': f'「{user_idiom}」不是标准成语，请换一个',
                'current_idiom': IdiomSerializer(current_idiom).data,
                'score': session.score,
                'history': session.history
            })

        last_char = current_idiom.last_char
        last_pinyin = current_idiom.last_pinyin
        first_char = idiom_obj.first_char
        first_pinyin = idiom_obj.first_pinyin

        if first_char != last_char and first_pinyin != last_pinyin:
            return Response({
                'success': False,
                'message': f'需要以「{last_char}」({last_pinyin}) 开头，「{user_idiom}」不符合要求',
                'current_idiom': IdiomSerializer(current_idiom).data,
                'score': session.score,
                'history': session.history
            })

        used_idioms = [h['idiom'] for h in session.history]
        if user_idiom in used_idioms:
            return Response({
                'success': False,
                'message': f'「{user_idiom}」已经用过了，请换一个',
                'current_idiom': IdiomSerializer(current_idiom).data,
                'score': session.score,
                'history': session.history
            })

        session.score += 10
        session.history.append({
            'idiom': idiom_obj.word,
            'pinyin': idiom_obj.pinyin,
            'meaning': idiom_obj.meaning,
            'is_system': False
        })

        next_candidates = Idiom.objects.filter(
            first_pinyin=idiom_obj.last_pinyin
        ).exclude(word__in=[h['idiom'] for h in session.history])

        if not next_candidates.exists():
            session.current_idiom = idiom_obj
            session.save()
            return Response({
                'success': True,
                'message': '恭喜！你赢了！系统接不上了',
                'current_idiom': IdiomSerializer(idiom_obj).data,
                'score': session.score,
                'history': session.history,
                'game_over': True,
                'winner': 'user'
            })

        next_idiom = random.choice(next_candidates)
        session.current_idiom = next_idiom
        session.history.append({
            'idiom': next_idiom.word,
            'pinyin': next_idiom.pinyin,
            'meaning': next_idiom.meaning,
            'is_system': True
        })
        session.save()

        return Response({
            'success': True,
            'message': '回答正确！',
            'current_idiom': IdiomSerializer(next_idiom).data,
            'score': session.score,
            'history': session.history
        })


class IdiomCheckView(APIView):
    def get(self, request):
        word = request.query_params.get('word', '').strip()
        if not word:
            return Response(
                {'success': False, 'message': '请输入成语'},
                status=status.HTTP_400_BAD_REQUEST
            )

        idiom = Idiom.objects.filter(word=word).first()
        if idiom:
            return Response({
                'success': True,
                'is_idiom': True,
                'idiom': IdiomSerializer(idiom).data
            })
        else:
            return Response({
                'success': True,
                'is_idiom': False,
                'message': '不是标准成语'
            })


class GameHintView(APIView):
    def post(self, request):
        session_id = request.data.get('session_id')
        if not session_id:
            return Response(
                {'success': False, 'message': '缺少session_id'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            session = GameSession.objects.get(session_id=session_id)
        except GameSession.DoesNotExist:
            return Response(
                {'success': False, 'message': '会话不存在'},
                status=status.HTTP_404_NOT_FOUND
            )

        current_idiom = session.current_idiom
        used_idioms = [h['idiom'] for h in session.history]

        hints = Idiom.objects.filter(
            first_pinyin=current_idiom.last_pinyin
        ).exclude(word__in=used_idioms)[:5]

        return Response({
            'success': True,
            'current_idiom': IdiomSerializer(current_idiom).data,
            'hints': IdiomSerializer(hints, many=True).data
        })
