#!/usr/bin/env bash
# 一键部署脚本（Ubuntu，阿里云 2C2G）。
# 用法：sudo bash deploy/setup.sh
# 假设代码已 clone 到 /var/www/guorong（或修改 APP_DIR）。
set -euo pipefail

APP_DIR="${APP_DIR:-/var/www/guorong}"
echo "==> 部署目录：$APP_DIR"

# 当前仓库根目录
REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

echo "==> 安装系统依赖"
apt-get update -y
apt-get install -y python3 python3-venv python3-pip nginx
# 安装 Node（构建前端）；若已装可跳过
if ! command -v node >/dev/null 2>&1; then
  curl -fsSL https://deb.nodesource.com/setup_20.x | bash -
  apt-get install -y nodejs
fi

echo "==> 同步代码到 $APP_DIR"
mkdir -p "$APP_DIR"
rsync -a --exclude node_modules --exclude .venv --exclude '*.db*' "$REPO_DIR"/ "$APP_DIR"/

echo "==> 后端：创建 venv 并安装依赖"
cd "$APP_DIR/backend"
python3 -m venv .venv
. .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

if [ ! -f .env ]; then
  echo "==> 复制 .env.example 为 .env（请务必修改其中的密钥！）"
  cp .env.example .env
fi

echo "==> 初始化数据库（启动时自动建表 + 建管理员）"
python -c "from app.core.database import Base, engine; from app import models; Base.metadata.create_all(bind=engine); print('DB ready')"
deactivate

echo "==> 构建前端"
cd "$APP_DIR/frontend-quiz" && npm install && npm run build
cd "$APP_DIR/frontend-admin" && npm install && npm run build

echo "==> 部署静态文件"
mkdir -p /var/www/guorong/quiz /var/www/guorong/admin /var/www/guorong/assets
cp -r "$APP_DIR/frontend-quiz/dist/." /var/www/guorong/quiz/
cp -r "$APP_DIR/frontend-admin/dist/." /var/www/guorong/admin/
cp -r "$APP_DIR/assets/." /var/www/guorong/assets/ 2>/dev/null || true

echo "==> 配置 systemd 后端服务"
cp "$APP_DIR/deploy/guorong-backend.service" /etc/systemd/system/
systemctl daemon-reload
systemctl enable guorong-backend
systemctl restart guorong-backend

echo "==> 配置 Nginx"
cp "$APP_DIR/nginx/guorong.conf" /etc/nginx/sites-available/guorong.conf
ln -sf /etc/nginx/sites-available/guorong.conf /etc/nginx/sites-enabled/guorong.conf
rm -f /etc/nginx/sites-enabled/default
nginx -t && systemctl reload nginx

echo "==> 完成！"
echo "    C 端：  http://<公网IP>/"
echo "    管理端：http://<公网IP>/admin"
echo "    API 文档：http://<公网IP>/api/docs（生产可关闭）"
echo "    记得：1) 修改 backend/.env 密钥；2) 配置 ARK / 公众号；3) certbot 上 HTTPS"
