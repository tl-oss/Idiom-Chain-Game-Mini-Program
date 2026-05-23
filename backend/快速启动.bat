@echo off
echo ========================================
echo     成语接龙后端快速启动脚本
echo ========================================
echo.

echo [1/6] 检查 Python 环境...
python --version
if errorlevel 1 (
    echo 错误: 未找到 Python，请先安装 Python 3.8+
    pause
    exit /b 1
)
echo Python 环境正常
echo.

echo [2/6] 创建虚拟环境（如果不存在）...
if not exist "venv" (
    python -m venv venv
    echo 虚拟环境创建成功
) else (
    echo 虚拟环境已存在
)
echo.

echo [3/6] 激活虚拟环境并安装依赖...
call venv\Scripts\activate.bat

pip install pipwin
pipwin install mysqlclient
pip install -r requirements.txt
echo 依赖安装完成
echo.

echo [4/6] 数据库迁移...
python manage.py makemigrations game
python manage.py migrate
echo 数据库迁移完成
echo.

echo [5/6] 导入成语数据...
python manage.py import_idioms
echo 成语数据导入完成
echo.

echo [6/6] 启动后端服务...
echo.
echo ========================================
echo  后端服务启动中...
echo  访问地址: http://127.0.0.1:8000
echo  API 地址: http://127.0.0.1:8000/api/
echo  后台管理: http://127.0.0.1:8000/admin/
echo ========================================
echo.

python manage.py runserver 0.0.0.0:8000

pause
