"""EasyShop Ngrok 一键部署 — python ngrok_deploy.py"""
import sys
import os
import subprocess
import time
import threading

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ngrok 优先使用项目目录下的 ngrok.exe
NGROK_EXE = os.path.join(BASE_DIR, "ngrok.exe")
NGROK = NGROK_EXE if os.path.isfile(NGROK_EXE) else "ngrok"

# ── 0. 检查 ngrok 是否安装 ──
try:
    subprocess.run([NGROK, "version"], capture_output=True, check=True)
except (subprocess.CalledProcessError, FileNotFoundError):
    print("[ERROR] ngrok 未安装或不在 PATH 中")
    print("  请先下载 ngrok: https://ngrok.com/download")
    print("  或将 ngrok.exe 放到项目目录下")
    input("\nPress Enter to exit...")
    sys.exit(1)

print("=" * 60)
print("  EasyShop — Ngrok 部署模式")
print("=" * 60)
print()

# ── 1. 安装后端依赖 ──
print("[1/4] 检查后端依赖...")
os.chdir(os.path.join(BASE_DIR, "backend"))
try:
    import fastapi, uvicorn
except ImportError:
    print("  安装中...")
    ret = subprocess.run(
        [sys.executable, "-m", "pip", "install", "-r", "requirements.txt", "--quiet"],
        capture_output=False
    )
    if ret.returncode != 0:
        print("[ERROR] 依赖安装失败")
        input("\nPress Enter to exit...")
        sys.exit(1)
print("  ✓ 后端依赖就绪")

# ── 2. 构建前端 ──
print("[2/4] 构建前端...")
frontend_dir = os.path.join(BASE_DIR, "frontend")
dist_dir = os.path.join(frontend_dir, "dist")

# 检查 node_modules
if not os.path.isdir(os.path.join(frontend_dir, "node_modules")):
    print("  安装前端依赖...")
    ret = subprocess.run(["npm", "install"], cwd=frontend_dir, shell=True)
    if ret.returncode != 0:
        print("[ERROR] npm install 失败")
        input("\nPress Enter to exit...")
        sys.exit(1)

# 构建
ret = subprocess.run(["npm", "run", "build"], cwd=frontend_dir, shell=True)
if ret.returncode != 0:
    print("[ERROR] 前端构建失败")
    input("\nPress Enter to exit...")
    sys.exit(1)
print("  ✓ 前端构建完成")

# ── 3. 启动后端 ──
print("[3/4] 启动后端服务器 (端口 8000)...")

def start_backend():
    os.chdir(os.path.join(BASE_DIR, "backend"))
    subprocess.run(
        [sys.executable, "-m", "uvicorn", "app.main:app",
         "--host", "0.0.0.0", "--port", "8000",
         "--proxy-headers", "--forwarded-allow-ips", "*"],
        capture_output=False
    )

backend_thread = threading.Thread(target=start_backend, daemon=True)
backend_thread.start()
time.sleep(2)
print("  ✓ 后端已启动")

# ── 4. 启动 ngrok ──
print("[4/4] 启动 ngrok 隧道...")
print()
print("=" * 60)
print("  ngrok 公网地址将在下方显示：")
print("  （按 Ctrl+C 停止所有服务）")
print("=" * 60)
print()

try:
    subprocess.run(
        [NGROK, "http", "8000", "--log=stdout"],
        cwd=BASE_DIR
    )
except KeyboardInterrupt:
    print("\n正在关闭...")
    print("已停止。")
