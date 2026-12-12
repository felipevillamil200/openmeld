# API de OpenForge. Incluye Node, CLIs de IA (Codex/Claude/Gemini) y Chromium (Playwright).
# Compatible con Render (PORT inyectado) y Hugging Face Spaces (uid 1000, puerto 7860 por defecto).
FROM python:3.12-slim
ENV DEBIAN_FRONTEND=noninteractive PLAYWRIGHT_BROWSERS_PATH=/opt/pw
RUN apt-get update && apt-get install -y --no-install-recommends curl ca-certificates gnupg git libatomic1 \
 && curl -fsSL https://deb.nodesource.com/setup_22.x | bash - \
 && apt-get install -y --no-install-recommends nodejs && rm -rf /var/lib/apt/lists/*

# CLIs de suscripción. Codex necesita el paquete de plataforma (linux-x64) o el binario stub falla.
RUN npm install -g @anthropic-ai/claude-code @google/gemini-cli \
 && CODEX_V=$(npm view @openai/codex version) \
 && npm install -g "@openai/codex@${CODEX_V}" "@openai/codex@${CODEX_V}-linux-x64" \
 && codex --version \
 && npm cache clean --force

RUN useradd -m -u 1000 user
WORKDIR /app
COPY --chown=user requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
 && python -m playwright install --with-deps chromium && chmod -R a+rX /opt/pw
COPY --chown=user . .
# /app lo crea root con WORKDIR: sin esto, USER user no puede mkdir data → 500 en POST /api/projects
RUN mkdir -p /app/data /tmp/openforge-sesiones /tmp/openforge-data \
 && chown -R user:user /app /tmp/openforge-sesiones /tmp/openforge-data
USER user
ENV HOME=/home/user PATH=/home/user/.local/bin:$PATH
# Render inyecta PORT; en HF Spaces no hay PORT → 7860.
ENV OPENFORGE_SANDBOX=local PORT=7860 \
    OPENFORGE_SESIONES=/tmp/openforge-sesiones \
    OPENFORGE_DATA=/tmp/openforge-data/db.json \
    OPENFORGE_CLI_CONCURRENCIA=1
EXPOSE 7860
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT} --proxy-headers --forwarded-allow-ips=*"]
