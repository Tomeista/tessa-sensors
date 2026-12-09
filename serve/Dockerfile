# RUL prediction API. Build from the repository root:
#   docker compose up --build                                    (recommended, see compose.yaml)
#   docker build -f serve/Dockerfile -t ie-rul . && docker run --rm -p 8000:8000 ie-rul
# Another subset:  docker run --rm -p 8000:8000 -e RUL_ARTIFACT=artifacts/tcn_ensemble/FD002 ie-rul
# 95 % intervals:  docker run --rm -p 8000:8000 -e RUL_INTERVAL=95 ie-rul       (90 | 95 | 99)
# Works on x86_64 and arm64 (Apple Silicon): uv.lock pins CPU-only torch wheels for both.

# ---- build stage: install the exact versions from uv.lock into /app/.venv -------------------------------
FROM python:3.12-slim AS build
COPY --from=ghcr.io/astral-sh/uv:0.13.9 /uv /bin/uv
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never UV_PYTHON=/usr/local/bin/python3.12
WORKDIR /app
COPY pyproject.toml uv.lock .python-version ./
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev --no-install-project

# ---- runtime stage: same Python base, no uv, no build cache, non-root user ------------------------------
FROM python:3.12-slim
RUN useradd --create-home --uid 1000 app
WORKDIR /app
COPY --from=build /app/.venv .venv
COPY src/ src/
COPY serve/ serve/
COPY artifacts/tcn_ensemble/ artifacts/tcn_ensemble/

ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    RUL_ARTIFACT=artifacts/tcn_ensemble/FD001 \
    RUL_INTERVAL=90 \
    TORCH_NUM_THREADS=2
USER app
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=4)"]
CMD ["uvicorn", "serve.app:app", "--host", "0.0.0.0", "--port", "8000"]
