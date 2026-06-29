@echo off
chcp 65001 >nul
title EasyShop - Ngrok Deploy

echo ======================================================
echo   EasyShop - Ngrok 一键部署
echo ======================================================
echo.

REM 检查 Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python 未找到！
    echo   请先安装 Python 3.9+ https://python.org
    pause
    exit /b
)

REM 设置 ngrok 路径（优先使用项目目录下的 ngrok.exe）
set NGROK_EXE=%~dp0ngrok.exe
if exist "%NGROK_EXE%" (
    set NGROK=%NGROK_EXE%
) else (
    set NGROK=ngrok
)

%NGROK% version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] ngrok 未找到！
    echo   请下载 ngrok: https://ngrok.com/download
    echo   或将 ngrok.exe 放到此目录
    pause
    exit /b
)

echo   ✓ Python 就绪
echo   ✓ ngrok 就绪
echo.

REM 安装后端依赖
echo [1/4] 安装后端依赖...
cd /d "%~dp0backend"
python -m pip install -r requirements.txt --quiet 2>&1
if %errorlevel% neq 0 (
    echo [WARN] 部分依赖安装可能失败，尝试继续...
)
echo   ✓ 完成
echo.

REM 安装前端依赖 + 构建
echo [2/4] 构建前端...
cd /d "%~dp0frontend"
if not exist "node_modules" (
    echo   安装 npm 依赖...
    call npm install
    if %errorlevel% neq 0 (
        echo [ERROR] npm install 失败
        pause
        exit /b
    )
)
call npm run build
if %errorlevel% neq 0 (
    echo [ERROR] 前端构建失败
    pause
    exit /b
)
echo   ✓ 前端构建完成
echo.

REM 回到项目根目录
cd /d "%~dp0"

REM 启动后端（后台）
echo [3/4] 启动后端服务器...
start "EasyShop-Backend" /MIN cmd /c "cd /d %~dp0backend && python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --proxy-headers --forwarded-allow-ips *"
echo   ✓ 后端已启动 (端口 8000)
timeout /t 2 /nobreak >nul
echo.

REM 启动 ngrok
echo [4/4] 启动 ngrok 隧道...
echo.
echo ======================================================
echo   部署完成！
echo.
echo   访问 ngrok 终端窗口显示的 Forwarding 地址
echo   格式: https://xxxx.ngrok-free.app
echo.
echo   按 Ctrl+C 可停止 ngrok
echo   (后端窗口需手动关闭)
echo ======================================================
echo.

%NGROK% http 8000 --log=stdout

echo.
echo ngrok 已停止。后端仍在运行。
echo 关闭后端窗口: 找到 "EasyShop-Backend" 窗口并关闭。
pause
