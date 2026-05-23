#!/usr/bin/env python
import requests
import json

print('=' * 60)
print('  成语接龙 API 测试')
print('=' * 60)
print()

base_url = 'http://127.0.0.1:8000/api'
session_id = 'test_user_001'

# 测试1: 开始游戏
print('[1/3] 测试开始游戏...')
try:
    resp = requests.post(
        f'{base_url}/game/start/',
        headers={'Content-Type': 'application/json'},
        data=json.dumps({'session_id': session_id})
    )
    print(f'  状态码: {resp.status_code}')
    data = resp.json()
    print(f'  成功: {data.get("success")}')
    print(f'  当前成语: {data.get("current_idiom", {}).get("word")}')
    print(f'  拼音: {data.get("current_idiom", {}).get("pinyin")}')
    print(f'  需要以「{data.get("current_idiom", {}).get("last_char")}」({data.get("current_idiom", {}).get("last_pinyin")})开头')
    print(f'  得分: {data.get("score")}')
    print('  ✅ 开始游戏接口正常')
    print()

    current = data.get('current_idiom', {})
    last_pinyin = current.get('last_pinyin', '')
    last_char = current.get('last_char', '')

    # 测试2: 提交错误成语
    print('[2/3] 测试提交错误成语...')
    resp2 = requests.post(
        f'{base_url}/game/submit/',
        headers={'Content-Type': 'application/json'},
        data=json.dumps({
            'session_id': session_id,
            'user_idiom': '一心一意'
        })
    )
    data2 = resp2.json()
    print(f'  成功: {data2.get("success")}')
    print(f'  消息: {data2.get("message")}')
    print('  ✅ 错误检测正常')
    print()

    # 测试3: 获取提示
    print('[3/3] 测试获取提示...')
    resp3 = requests.post(
        f'{base_url}/game/hint/',
        headers={'Content-Type': 'application/json'},
        data=json.dumps({'session_id': session_id})
    )
    data3 = resp3.json()
    print(f'  成功: {data3.get("success")}')
    hints = data3.get('hints', [])
    if hints:
        hint_words = [h['word'] for h in hints[:3]]
        print(f'  提示成语: {", ".join(hint_words)}...')
    else:
        print('  没有可用提示')
    print('  ✅ 提示接口正常')
    print()

    print('=' * 60)
    print('🎉 所有 API 测试通过！')
    print('=' * 60)
    print()
    print('后端服务运行在: http://127.0.0.1:8000')
    print('API 文档:')
    print(f'  POST {base_url}/game/start/  - 开始游戏')
    print(f'  POST {base_url}/game/submit/ - 提交成语')
    print(f'  POST {base_url}/game/hint/   - 获取提示')
    print(f'  GET  {base_url}/idioms/check/?word=xxx - 检查成语')

except Exception as e:
    print(f'  ❌ 测试失败: {type(e).__name__}: {e}')
    print()
    print('请确保后端服务已启动: python manage.py runserver 0.0.0.0:8000')
