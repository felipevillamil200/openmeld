# API de OpenForge. Incluye Node (para instalar y construir los proyectos que se adaptan) y Chromium
# (para la prueba de Playwright). Dentro del contenedor la ejecución aislada usa el modo «local».
FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends curl ca-certificates gnupg libatomic1 \
 && curl -fsSL https://deb.nodesource.com/setup_22.x | bash - \
 && apt-get install -y --no-install-recommends nodejs && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && python -m playwright install --with-deps chromium
COPY . .
# PORT lo pone la plataforma (Render, Railway, Fly, Hugging Face…); en local, 8000.
ENV OPENFORGE_SANDBOX=local PORT=8000
EXPOSE 8000
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT} --proxy-headers --forwarded-allow-ips=*"]
