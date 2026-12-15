# Sistem Reservasi Hotel Mini (BTIW-050)

Aplikasi multi-tier (Nginx + Flask API + PostgreSQL) untuk praktikum Cloud Computing (Modul 5-8).

## Struktur Direktori
- `frontend/`: Aset statis HTML/CSS/JS dan konfigurasi Nginx (`nginx.conf`) sebagai reverse proxy.
- `backend/`: REST API Python Flask + `boto3` (IAM Role S3 integration) dan `Dockerfile` multi-stage build.
- `docker-compose.yml`: Orkestrasi lokal dengan internal bridge network, named volume, dan healthcheck.
- `infra/`: Skrip dan policy untuk deployment AWS (User Data, IAM S3 Policy, S3 Lifecycle Policy, k6 Stress Test).

## Menjalankan Secara Lokal (Modul 5)
```bash
docker compose up -d --build
docker compose ps
docker images
```
Uji persistensi:
```bash
curl -X POST http://localhost/api/reservations -H "Content-Type: application/json" \
  -d '{"guest_name":"Budi Santoso","room_number":"101","check_in":"2026-12-20","check_out":"2026-12-22"}'
docker compose down
docker compose up -d
curl http://localhost/api/reservations
```
