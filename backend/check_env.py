#!/usr/bin/env python
import os
import sys

def check_python():
    print('[1/6] 检查 Python 版本...')
    version = sys.version_info
    print(f'  Python 版本: {version.major}.{version.minor}.{version.micro}')
    if version.major >= 3 and version.minor >= 8:
        print('  ✅ Python 版本符合要求 (>= 3.8)')
        return True
    else:
        print('  ❌ Python 版本过低，需要 3.8+')
        return False

def check_django():
    print('\n[2/6] 检查 Django...')
    try:
        import django
        print(f'  Django 版本: {django.__version__}')
        print('  ✅ Django 已安装')
        return True
    except ImportError:
        print('  ❌ Django 未安装')
        return False

def check_mysqlclient():
    print('\n[3/6] 检查 mysqlclient...')
    try:
        import MySQLdb
        print('  ✅ mysqlclient 已安装')
        return True
    except ImportError as e:
        print(f'  ❌ mysqlclient 未安装: {e}')
        print('  请运行: pip install pipwin && pipwin install mysqlclient')
        return False

def check_db_connection():
    print('\n[4/6] 检查数据库连接...')
    try:
        import MySQLdb
        from dotenv import load_dotenv
        load_dotenv()

        conn = MySQLdb.connect(
            host=os.getenv('DB_HOST', '127.0.0.1'),
            port=int(os.getenv('DB_PORT', 3306)),
            user=os.getenv('DB_USER', 'root'),
            password=os.getenv('DB_PASSWORD', ''),
            charset='utf8mb4'
        )
        print('  ✅ 数据库连接成功')

        cur = conn.cursor()
        db_name = os.getenv('DB_NAME', 'idiom_game')
        cur.execute(f"SHOW DATABASES LIKE '{db_name}'")
        if cur.fetchone():
            print(f'  ✅ 数据库 {db_name} 已存在')
        else:
            print(f'  ⚠️  数据库 {db_name} 不存在，请创建:')
            print(f'     CREATE DATABASE {db_name} DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;')
        conn.close()
        return True
    except Exception as e:
        print(f'  ❌ 数据库连接失败: {type(e).__name__}: {e}')
        print('\n  常见原因:')
        print('  1. MySQL 服务未启动，请运行: net start mysql80')
        print('  2. 用户名或密码错误，请检查 .env 文件')
        print('  3. MySQL 端口不正确 (默认 3306)')
        return False

def check_env_file():
    print('\n[5/6] 检查 .env 配置文件...')
    env_path = os.path.join(os.path.dirname(__file__), '.env')
    if os.path.exists(env_path):
        print('  ✅ .env 文件存在')
        with open(env_path, 'r', encoding='utf-8') as f:
            content = f.read()
        if 'DB_PASSWORD=' in content:
            for line in content.strip().split('\n'):
                if line.startswith('DB_PASSWORD='):
                    pwd = line.split('=', 1)[1].strip()
                    if pwd in ['', 'your_password', '123456']:
                        print(f'  ⚠️  数据库密码可能不正确: {pwd}')
                        print('     请修改 .env 文件中的 DB_PASSWORD 为你的实际密码')
        return True
    else:
        print('  ❌ .env 文件不存在，请复制 .env.example 为 .env')
        return False

def check_dependencies():
    print('\n[6/6] 检查其他依赖...')
    packages = [
        ('rest_framework', 'Django REST Framework'),
        ('corsheaders', 'django-cors-headers'),
        ('dotenv', 'python-dotenv'),
        ('pypinyin', 'pypinyin'),
    ]
    all_ok = True
    for pkg, name in packages:
        try:
            __import__(pkg)
            print(f'  ✅ {name} 已安装')
        except ImportError:
            print(f'  ❌ {name} 未安装')
            all_ok = False
    return all_ok

def main():
    print('=' * 60)
    print('  成语接龙后端环境检查工具')
    print('=' * 60)
    print()

    results = []
    results.append(('Python 版本', check_python()))
    results.append(('Django', check_django()))
    results.append(('mysqlclient', check_mysqlclient()))
    results.append(('.env 文件', check_env_file()))
    results.append(('数据库连接', check_db_connection()))
    results.append(('其他依赖', check_dependencies()))

    print('\n' + '=' * 60)
    print('  检查结果汇总')
    print('=' * 60)
    all_passed = True
    for name, ok in results:
        status = '✅ 通过' if ok else '❌ 失败'
        print(f'  {name}: {status}')
        if not ok:
            all_passed = False

    print()
    if all_passed:
        print('🎉 所有检查通过！可以继续执行:')
        print('   python manage.py makemigrations game')
        print('   python manage.py migrate')
        print('   python manage.py import_idioms')
        print('   python manage.py runserver 0.0.0.0:8000')
    else:
        print('⚠️  部分检查未通过，请修复后再试。')
        print()
        print('如果需要使用 SQLite（不需要 MySQL），可以修改 settings.py 中的 DATABASES 配置:')
        print('''
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}
''')
    print('=' * 60)

if __name__ == '__main__':
    main()
