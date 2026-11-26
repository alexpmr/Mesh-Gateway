FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml README.md ./
COPY mesh_gateway ./mesh_gateway
RUN pip install --no-cache-dir . && useradd -r -G dialout gateway
USER gateway
# A configuração é montada em /config (veja docker-compose.yml).
ENTRYPOINT ["mesh-gateway", "-c", "/config/config.yaml"]
