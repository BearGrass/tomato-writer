#!/bin/bash

# 番茄写作助手 - 一键启动脚本
# Tomato Writer - One-click Start Script

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
ORANGE='\033[0;33m'
NC='\033[0m' # No Color

# 项目根目录
PROJECT_ROOT="$(cd "$(dirname "$0")" && pwd)"
BACKEND_DIR="$PROJECT_ROOT/backend"
FRONTEND_DIR="$PROJECT_ROOT/frontend"

# 打印带颜色的消息
print_info() {
    echo -e "${ORANGE}🍅 $1${NC}"
}

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

# 检查 Python
check_python() {
    if command -v python3 &> /dev/null; then
        PYTHON_CMD="python3"
    elif command -v python &> /dev/null; then
        PYTHON_CMD="python"
    else
        print_error "未找到 Python，请先安装 Python 3.10+"
        exit 1
    fi

    PYTHON_VERSION=$($PYTHON_CMD --version 2>&1 | awk '{print $2}')
    print_success "Python 版本: $PYTHON_VERSION"
}

# 检查 Node.js
check_node() {
    if ! command -v node &> /dev/null; then
        print_error "未找到 Node.js，请先安装 Node.js 18+"
        exit 1
    fi

    NODE_VERSION=$(node --version)
    print_success "Node.js 版本: $NODE_VERSION"
}

# 初始化后端
init_backend() {
    print_info "初始化后端..."
    cd "$BACKEND_DIR"

    # 创建虚拟环境
    if [ ! -d "venv" ]; then
        print_info "创建 Python 虚拟环境..."
        $PYTHON_CMD -m venv venv
    fi

    # 激活虚拟环境
    source venv/bin/activate

    # 安装依赖
    print_info "安装后端依赖..."
    pip install -q -r requirements.txt

    # 检查环境变量
    if [ ! -f ".env" ]; then
        print_warning "未找到 .env 文件，使用默认配置"
        if [ -f ".env.example" ]; then
            cp .env.example .env
            print_info "已从 .env.example 创建 .env 文件"
        fi
    fi

    print_success "后端初始化完成"
}

# 初始化前端
init_frontend() {
    print_info "初始化前端..."
    cd "$FRONTEND_DIR"

    # 安装依赖
    if [ ! -d "node_modules" ]; then
        print_info "安装前端依赖..."
        npm install --silent
    fi

    print_success "前端初始化完成"
}

# 启动后端
start_backend() {
    print_info "启动后端服务..."
    cd "$BACKEND_DIR"

    # 激活虚拟环境
    source venv/bin/activate

    # 启动后端（后台运行）
    nohup uvicorn app.main:app --host 0.0.0.0 --port 8000 > "$PROJECT_ROOT/backend.log" 2>&1 &
    BACKEND_PID=$!
    echo $BACKEND_PID > "$PROJECT_ROOT/.backend.pid"

    # 等待后端启动
    sleep 2

    # 获取本机 IP
    LOCAL_IP=$(hostname -I | awk '{print $1}')

    # 检查后端是否启动成功
    if curl -s http://localhost:8000/api/health > /dev/null 2>&1; then
        print_success "后端服务已启动 (PID: $BACKEND_PID)"
        print_info "本地访问: http://localhost:8000"
        if [ -n "$LOCAL_IP" ]; then
            print_info "局域网访问: http://$LOCAL_IP:8000"
        fi
        print_info "API 文档: http://localhost:8000/docs"
    else
        print_error "后端启动失败，请查看 backend.log"
        exit 1
    fi
}

# 启动前端
start_frontend() {
    print_info "启动前端服务..."
    cd "$FRONTEND_DIR"

    # 启动前端（后台运行）
    # 使用 vite 的 --host 参数监听所有网卡
    nohup npm run dev -- --host 0.0.0.0 > "$PROJECT_ROOT/frontend.log" 2>&1 &
    FRONTEND_PID=$!
    echo $FRONTEND_PID > "$PROJECT_ROOT/.frontend.pid"

    # 等待前端启动
    sleep 3

    # 获取本机 IP
    LOCAL_IP=$(hostname -I | awk '{print $1}')

    print_success "前端服务已启动 (PID: $FRONTEND_PID)"
    print_info "本地访问: http://localhost:5173"
    if [ -n "$LOCAL_IP" ]; then
        print_info "局域网访问: http://$LOCAL_IP:5173"
    fi
}

# 停止服务
stop_services() {
    print_info "停止服务..."

    if [ -f "$PROJECT_ROOT/.backend.pid" ]; then
        BACKEND_PID=$(cat "$PROJECT_ROOT/.backend.pid")
        if kill -0 $BACKEND_PID 2>/dev/null; then
            kill $BACKEND_PID
            print_success "后端服务已停止"
        fi
        rm "$PROJECT_ROOT/.backend.pid"
    fi

    if [ -f "$PROJECT_ROOT/.frontend.pid" ]; then
        FRONTEND_PID=$(cat "$PROJECT_ROOT/.frontend.pid")
        if kill -0 $FRONTEND_PID 2>/dev/null; then
            kill $FRONTEND_PID
            print_success "前端服务已停止"
        fi
        rm "$PROJECT_ROOT/.frontend.pid"
    fi

    # 清理可能的僵尸进程
    pkill -f "uvicorn app.main:app" 2>/dev/null || true
    pkill -f "vite" 2>/dev/null || true

    print_success "所有服务已停止"
}

# 显示状态
show_status() {
    echo ""
    print_info "=============================================="
    print_info "  🍅 番茄写作助手 - 服务状态"
    print_info "=============================================="
    echo ""

    # 获取本机 IP
    LOCAL_IP=$(hostname -I | awk '{print $1}')

    # 检查后端
    if curl -s http://localhost:8000/api/health > /dev/null 2>&1; then
        print_success "后端服务: 运行中"
        echo -e "  本地: ${GREEN}http://localhost:8000${NC}"
        if [ -n "$LOCAL_IP" ]; then
            echo -e "  局域网: ${GREEN}http://$LOCAL_IP:8000${NC}"
        fi
    else
        print_error "后端服务: 未运行"
    fi

    # 检查前端
    if curl -s http://localhost:5173 > /dev/null 2>&1; then
        print_success "前端服务: 运行中"
        echo -e "  本地: ${GREEN}http://localhost:5173${NC}"
        if [ -n "$LOCAL_IP" ]; then
            echo -e "  局域网: ${GREEN}http://$LOCAL_IP:5173${NC}"
        fi
    else
        print_error "前端服务: 未运行"
    fi

    echo ""
    print_info "API 文档: http://localhost:8000/docs"
    echo ""
}

# 显示帮助
show_help() {
    echo ""
    echo -e "${ORANGE}🍅 番茄写作助手 - 启动脚本${NC}"
    echo ""
    echo "用法: ./start.sh [命令]"
    echo ""
    echo "命令:"
    echo "  start     启动所有服务（默认）"
    echo "  stop      停止所有服务"
    echo "  restart   重启所有服务"
    echo "  status    查看服务状态"
    echo "  init      初始化项目（安装依赖）"
    echo "  logs      查看日志"
    echo "  help      显示帮助信息"
    echo ""
    echo "示例:"
    echo "  ./start.sh           # 启动服务"
    echo "  ./start.sh start     # 启动服务"
    echo "  ./start.sh stop      # 停止服务"
    echo "  ./start.sh restart   # 重启服务"
    echo ""
}

# 查看日志
show_logs() {
    echo ""
    print_info "后端日志 (Ctrl+C 退出):"
    echo "----------------------------------------"
    tail -f "$PROJECT_ROOT/backend.log" 2>/dev/null || print_warning "日志文件不存在"
}

# 主函数
main() {
    case "${1:-start}" in
        start)
            print_info "正在启动番茄写作助手..."
            check_python
            check_node
            init_backend
            init_frontend
            start_backend
            start_frontend
            show_status
            ;;
        stop)
            stop_services
            ;;
        restart)
            stop_services
            sleep 1
            check_python
            check_node
            start_backend
            start_frontend
            show_status
            ;;
        status)
            show_status
            ;;
        init)
            check_python
            check_node
            init_backend
            init_frontend
            print_success "项目初始化完成！"
            print_info "运行 ./start.sh start 启动服务"
            ;;
        logs)
            show_logs
            ;;
        help|--help|-h)
            show_help
            ;;
        *)
            print_error "未知命令: $1"
            show_help
            exit 1
            ;;
    esac
}

# 运行主函数
main "$@"