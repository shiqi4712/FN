#!/bin/bash
# ============================================
# 异议处理话术系统 - 阿里云一键部署脚本
# 支持: Alibaba Cloud Linux / CentOS / Ubuntu
# ============================================

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_NAME="objection-system"
COMPOSE_FILE="$SCRIPT_DIR/docker-compose.yml"
ENV_FILE="$SCRIPT_DIR/.env"
BACKUP_DIR="$SCRIPT_DIR/backups"

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# 检测操作系统
detect_os() {
    if [ -f /etc/os-release ]; then
        . /etc/os-release
        OS=$ID
        VER=$VERSION_ID
    else
        log_error "无法检测操作系统"
        exit 1
    fi
    log_info "检测到操作系统: $OS $VER"
}

# 安装 Docker
install_docker() {
    if command -v docker &> /dev/null; then
        log_info "Docker 已安装，跳过"
        return
    fi

    log_info "正在安装 Docker..."
    case $OS in
        centos|rhel|almalinux|rocky|alinux)
            yum install -y yum-utils
            yum-config-manager --add-repo https://download.docker.com/linux/centos/docker-ce.repo || \
            yum-config-manager --add-repo https://mirrors.aliyun.com/docker-ce/linux/centos/docker-ce.repo
            yum install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin
            ;;
        ubuntu|debian)
            apt-get update
            apt-get install -y ca-certificates curl gnupg
            install -m 0755 -d /etc/apt/keyrings
            curl -fsSL https://download.docker.com/linux/ubuntu/gpg | gpg --dearmor -o /etc/apt/keyrings/docker.gpg || \
            curl -fsSL https://mirrors.aliyun.com/docker-ce/linux/ubuntu/gpg | gpg --dearmor -o /etc/apt/keyrings/docker.gpg
            chmod a+r /etc/apt/keyrings/docker.gpg
            echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | tee /etc/apt/sources.list.d/docker.list > /dev/null
            apt-get update
            apt-get install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin
            ;;
        *)
            log_error "不支持的操作系统: $OS"
            exit 1
            ;;
    esac

    systemctl start docker
    systemctl enable docker
    log_info "Docker 安装完成"
}

# 安装 Docker Compose
install_docker_compose() {
    if command -v docker-compose &> /dev/null || docker compose version &> /dev/null 2>&1; then
        log_info "Docker Compose 已安装，跳过"
        return
    fi

    log_info "正在安装 Docker Compose..."
    COMPOSE_VERSION=$(curl -s https://api.github.com/repos/docker/compose/releases/latest | grep '"tag_name":' | sed -E 's/.*"([^"]+)".*/\1/')
    if [ -z "$COMPOSE_VERSION" ]; then
        COMPOSE_VERSION="v2.27.0"
    fi
    curl -L "https://github.com/docker/compose/releases/download/${COMPOSE_VERSION}/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
    chmod +x /usr/local/bin/docker-compose
    ln -sf /usr/local/bin/docker-compose /usr/bin/docker-compose
    log_info "Docker Compose 安装完成"
}

# 配置阿里云镜像加速
configure_mirror() {
    if [ ! -f /etc/docker/daemon.json ]; then
        log_info "配置阿里云 Docker 镜像加速..."
        mkdir -p /etc/docker
        cat > /etc/docker/daemon.json << 'EOF'
{
  "registry-mirrors": [
    "https://mirror.ccs.tencentyun.com",
    "https://hub-mirror.c.163.com",
    "https://docker.mirrors.ustc.edu.cn"
  ]
}
EOF
        systemctl restart docker
        log_info "镜像加速配置完成"
    fi
}

# 初始化环境变量文件
init_env() {
    if [ ! -f "$ENV_FILE" ]; then
        if [ -f "$SCRIPT_DIR/.env.example" ]; then
            cp "$SCRIPT_DIR/.env.example" "$ENV_FILE"
            log_warn "已根据 .env.example 创建 .env 文件，请根据实际情况修改配置后再启动"
            log_warn "关键配置项: SECRET_KEY, LLM_API_KEY, ADMIN_DEFAULT_PASSWORD"
        else
            log_error "找不到 .env.example 文件"
            exit 1
        fi
    fi

    # 安全检查：禁止生产环境使用默认密钥或默认密码
    local secret_key=$(grep '^SECRET_KEY=' "$ENV_FILE" | cut -d'=' -f2)
    local admin_password=$(grep '^ADMIN_DEFAULT_PASSWORD=' "$ENV_FILE" | cut -d'=' -f2)

    if [ -z "$secret_key" ] || [ "$secret_key" = "your-super-secret-key-change-this" ] || [ "$secret_key" = "changeme" ]; then
        log_error "生产环境 SECRET_KEY 不能为默认值！请在 $ENV_FILE 中修改后再部署"
        exit 1
    fi

    if [ -z "$admin_password" ] || [ "$admin_password" = "admin123456" ]; then
        log_error "生产环境 ADMIN_DEFAULT_PASSWORD 不能为默认值！请在 $ENV_FILE 中修改后再部署"
        exit 1
    fi

    log_info "安全检查通过：SECRET_KEY 和 ADMIN_DEFAULT_PASSWORD 已自定义"
}

# 首次安装
install() {
    log_info "开始首次安装 $PROJECT_NAME ..."
    detect_os
    install_docker
    install_docker_compose
    configure_mirror
    init_env

    log_info "构建并启动服务..."
    cd "$SCRIPT_DIR"
    docker compose -f "$COMPOSE_FILE" --env-file "$ENV_FILE" pull
    docker compose -f "$COMPOSE_FILE" --env-file "$ENV_FILE" up -d --build

    log_info "等待数据库初始化..."
    sleep 15

    log_info "检查服务状态..."
    docker compose -f "$COMPOSE_FILE" ps

    IP=$(hostname -I | awk '{print $1}')
    echo ""
    echo -e "${GREEN}========================================${NC}"
    echo -e "${GREEN}  部署成功！${NC}"
    echo -e "${GREEN}========================================${NC}"
    echo -e "  访问地址: http://$IP"
    echo -e "  默认管理员账号: admin"
    echo -e "  请查看 .env 文件中的 ADMIN_DEFAULT_PASSWORD"
    echo -e "${GREEN}========================================${NC}"
    echo ""
    log_warn "生产环境请务必修改默认密码和 SECRET_KEY"
}

# 更新升级
update() {
    log_info "开始更新 $PROJECT_NAME ..."
    cd "$SCRIPT_DIR"

    log_info "备份当前数据..."
    backup

    log_info "拉取最新镜像并重启..."
    docker compose -f "$COMPOSE_FILE" --env-file "$ENV_FILE" pull
    docker compose -f "$COMPOSE_FILE" --env-file "$ENV_FILE" up -d --build

    log_info "执行数据库迁移..."
    docker compose -f "$COMPOSE_FILE" --env-file "$ENV_FILE" exec -T backend alembic upgrade head 2>/dev/null || \
    log_warn "数据库迁移命令未找到，请手动执行"

    log_info "更新完成"
}

# 备份数据
backup() {
    mkdir -p "$BACKUP_DIR"
    TIMESTAMP=$(date +%Y%m%d_%H%M%S)
    BACKUP_FILE="$BACKUP_DIR/backup_${TIMESTAMP}.sql"

    log_info "备份数据库到 $BACKUP_FILE ..."
    cd "$SCRIPT_DIR"
    docker compose -f "$COMPOSE_FILE" exec -T db mysqldump -u root -p"${DB_ROOT_PASSWORD:-root123456}" objection_system > "$BACKUP_FILE" 2>/dev/null || \
    log_warn "数据库备份可能失败，请检查数据库是否正常运行"

    # 清理 7 天前的备份
    find "$BACKUP_DIR" -name "backup_*.sql" -mtime +7 -delete
    log_info "备份完成，7 天前的旧备份已清理"
}

# 查看状态
status() {
    cd "$SCRIPT_DIR"
    docker compose -f "$COMPOSE_FILE" ps
}

# 查看日志
logs() {
    cd "$SCRIPT_DIR"
    SERVICE=${1:-}
    if [ -n "$SERVICE" ]; then
        docker compose -f "$COMPOSE_FILE" logs -f "$SERVICE"
    else
        docker compose -f "$COMPOSE_FILE" logs -f
    fi
}

# 卸载（保留数据卷）
uninstall() {
    log_warn "即将停止并删除所有容器..."
    read -p "确认继续? (y/N): " confirm
    if [ "$confirm" = "y" ] || [ "$confirm" = "Y" ]; then
        cd "$SCRIPT_DIR"
        docker compose -f "$COMPOSE_FILE" down
        log_info "容器已删除，数据卷保留在 Docker 中"
    else
        log_info "已取消"
    fi
}

# 使用说明
usage() {
    echo "用法: $0 {install|update|backup|status|logs|uninstall}"
    echo ""
    echo "  install    首次安装并启动所有服务"
    echo "  update     更新到最新版本（自动备份）"
    echo "  backup     手动备份数据库"
    echo "  status     查看服务运行状态"
    echo "  logs       查看日志，可指定服务名: ./deploy.sh logs backend"
    echo "  uninstall  停止并删除容器（保留数据）"
    echo ""
}

# 主入口
case "${1:-install}" in
    install)
        install
        ;;
    update)
        update
        ;;
    backup)
        backup
        ;;
    status)
        status
        ;;
    logs)
        logs "$2"
        ;;
    uninstall)
        uninstall
        ;;
    *)
        usage
        exit 1
        ;;
esac
