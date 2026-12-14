#!/usr/bin/env bash
# Membuat ulang database dari nol: skema, data awal, lalu migrasi bernomor.
# Pakai: bash db/reset.sh <user_mysql> [nama_database]
set -euo pipefail

# USER_DB="${1:?Pakai: bash db/reset.sh sakura_p03 sakura_db}" #punya p03
# USER_DB="${1:?Pakai: bash db/reset.sh sakura_p08 sakura_db}" #punya p08
NAMA_DB="${2:-sakura_db}"
FOLDER="$(cd "$(dirname "$0")" && pwd)"

read -rsp "Password MySQL untuk ${USER_DB}: " MYSQL_PWD
echo
export MYSQL_PWD

for berkas in "$FOLDER/schema.sql" "$FOLDER/seed.sql" "$FOLDER"/migrations/*.sql; do
  [ -e "$berkas" ] || continue
  echo "-> $(basename "$berkas")"
  mysql -u "$USER_DB" "$NAMA_DB" < "$berkas"
done

echo "Selesai. Isi tabel tasks:"
mysql -u "$USER_DB" "$NAMA_DB" -e "SELECT COUNT(*) AS jumlah_task FROM tasks"
