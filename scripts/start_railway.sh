#!/bin/bash
# Railway: tuzoq server (PORT da) va botni bir containerda ishga tushiradi.
# TRAP_BASE_URL ni Railway public URL ga o'rnating.
set -e
PORT="${PORT:-8080}"
# Tuzoq server — orqa fonda (Railway HTTP shu portga yuboradi)
uvicorn trap_server.app:app --host 0.0.0.0 --port "$PORT" &
# Bot — oldinga (asosiy process)
exec python -u bot.py
