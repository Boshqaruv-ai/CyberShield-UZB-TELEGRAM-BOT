# CyberShield UZ — bot va ma'lumotlar bazasi
FROM python:3.11-slim

WORKDIR /app

# Tizim paketlari (androguard uchun)
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY bot.py webapp_server.py ./
COPY services/ services/
COPY trap_server/ trap_server/
COPY scripts/ scripts/
RUN chmod +x scripts/start_railway.sh
COPY .env.example .

# Ma'lumotlar va loglar volume da saqlanadi
ENV PYTHONUNBUFFERED=1

CMD ["python", "-u", "bot.py"]
