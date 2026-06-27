#!/usr/bin/env bash
# SQLite 在线备份（WAL 安全），建议加入 crontab 每日执行：
#   0 3 * * * /var/www/guorong/deploy/backup_db.sh
set -euo pipefail

DB="${DB:-/var/www/guorong/backend/app/data/guorong.db}"
BACKUP_DIR="${BACKUP_DIR:-/var/www/guorong/backups}"
mkdir -p "$BACKUP_DIR"
TS=$(date +%Y%m%d_%H%M%S)
OUT="$BACKUP_DIR/guorong_$TS.db"

# 用 sqlite3 .backup 保证一致性（优于直接 cp）
sqlite3 "$DB" ".backup '$OUT'"
gzip "$OUT"
echo "已备份到 $OUT.gz"

# 仅保留最近 14 份
ls -1t "$BACKUP_DIR"/guorong_*.db.gz 2>/dev/null | tail -n +15 | xargs -r rm -f
