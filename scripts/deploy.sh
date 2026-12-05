#!/usr/bin/env bash
# Atualiza a aplicação na EC2 com o código já aprovado pela CI.
# Executado pelo workflow de CD no GitHub Actions Runner self-hosted.
set -euo pipefail

APP_DIR="/home/ubuntu/app"
SRC_DIR="${GITHUB_WORKSPACE:-$(pwd)}"
SERVICE="django-app"
HEALTH_URL="http://127.0.0.1:8000/users/"

echo ">> Copiando código de $SRC_DIR para $APP_DIR"
mkdir -p "$APP_DIR"
rsync -a --delete \
  --exclude ".git" --exclude "venv" --exclude ".env" --exclude "db.sqlite3" \
  "$SRC_DIR"/ "$APP_DIR"/

cd "$APP_DIR"

echo ">> Preparando ambiente virtual e dependências"
[ -d venv ] || python3 -m venv venv
venv/bin/pip install --upgrade pip
venv/bin/pip install -r requirements.txt

echo ">> Aplicando migrações"
set -a
# shellcheck disable=SC1091
source .env
set +a
venv/bin/python manage.py migrate --noinput
venv/bin/python manage.py check

echo ">> Reiniciando a aplicação"
sudo systemctl restart "$SERVICE"

echo ">> Verificando se a aplicação respondeu"
for _ in $(seq 1 10); do
  if curl -fsS "$HEALTH_URL" > /dev/null; then
    echo ">> Deploy concluído com sucesso (commit ${GITHUB_SHA:-local})"
    exit 0
  fi
  sleep 3
done

echo ">> ERRO: a aplicação não respondeu após o deploy"
sudo journalctl -u "$SERVICE" -n 50 --no-pager
exit 1
