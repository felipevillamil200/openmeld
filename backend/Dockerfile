# API de OpenForge. Incluye Node, CLIs de IA y Chromium (Playwright).
# Compatible con Render (PORT inyectado) y Hugging Face Spaces (uid 1000, puerto 7860).
FROM python:3.12-slim
ENV DEBIAN_FRONTEND=noninteractive PLAYWRIGHT_BROWSERS_PATH=/opt/pw
RUN apt-get update && apt-get install -y --no-install-recommends curl ca-certificates gnupg git libatomic1 \
 && curl -fsSL https://deb.nodesource.com/setup_22.x | bash - \
 && apt-get install -y --no-install-recommends nodejs && rm -rf /var/lib/apt/lists/*

# Claude + Gemini. Codex necesita también el paquete de plataforma linux-x64.
RUN npm install -g @anthropic-ai/claude-code @google/gemini-cli @openai/codex@latest \
 && CODEX_PLATFORM=$(node -e "const p=require('path');const {execSync}=require('child_process');const root=execSync('npm root -g').toString().trim();const v=require(p.join(root,'@openai/codex/package.json')).version;process.stdout.write('@openai/codex@'+v+'-linux-x64');") \
 && npm install -g "$CODEX_PLATFORM" \
 && ln -sf "$(npm root -g)/@openai/codex/bin/codex.js" /usr/local/bin/codex \
 && codex --version \
 && npm cache clean --force

RUN useradd -m -u 1000 user
WORKDIR /app
COPY --chown=user requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
 && python -m playwright install --with-deps chromium && chmod -R a+rX /opt/pw
COPY --chown=user . .
RUN mkdir -p /app/data /tmp/openforge-sesiones /tmp/openforge-data \
 && chown -R user:user /app /tmp/openforge-sesiones /tmp/openforge-data
USER user
ENV HOME=/home/user PATH=/home/user/.local/bin:$PATH
# Cursor CLI: agent / cursor-agent (login con NO_OPEN_BROWSER=1)
RUN curl -fsS https://cursor.com/install | bash \
 && (command -v agent >/dev/null || command -v cursor-agent >/dev/null)
ENV OPENFORGE_SANDBOX=local PORT=7860 \
    OPENFORGE_SESIONES=/tmp/openforge-sesiones \
    OPENFORGE_DATA=/tmp/openforge-data/db.json \
    OPENFORGE_CLI_CONCURRENCIA=1
EXPOSE 7860
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT} --proxy-headers --forwarded-allow-ips=*"]
