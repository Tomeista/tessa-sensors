# RUL prediction API. The trained models are not in the image (they are not in git either): train them first
# (README "Deployment"), then mount artifacts/ at /app/artifacts. Build and run from the repository root:
#   docker compose up --build                                    (recommended, mounts ./artifacts, see compose.yaml)
#   docker build -f serve/Dockerfile -t ie-rul .
#   docker run --rm -p 8000:8000 -v "$PWD/artifacts:/app/artifacts:ro,z" ie-rul
# Another subset:  add -e RUL_ARTIFACT=artifacts/tcn_ensemble/FD002
# 95 % intervals:  add -e RUL_INTERVAL=95                                         (90 | 95 | 99)
# ",z" relabels the folder for SELinux hosts (Fedora, RHEL); elsewhere it is ignored.
# Without models the API still starts, reports 503 on /health and /predict, and the healthcheck fails.
# Works on x86_64 and arm64 (Apple Silicon): uv.lock pins CPU-only torch wheels for both.

# ---- build stage: install the exact versions from uv.lock into /app/.venv -------------------------------
FROM python:3.12-slim AS build
COPY --from=ghcr.io/astral-sh/uv:0.13.9 /uv /bin/uv
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never UV_PYTHON=/usr/local/bin/python3.12
WORKDIR /app
COPY pyproject.toml uv.lock .python-version ./
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev --no-install-project

# ---- training stages: run src.run, only built on request (see `train` and `train-gpu` in compose.yaml) ---
# Docker pins the OS and the libraries, but not the CPU. The settings below also fix what the CPU would
# otherwise decide: the number of threads (src.run defaults to cores/2) and the instruction set of the kernels.
FROM python:3.12-slim AS train-base
# LightGBM needs the OpenMP runtime, which the slim image does not have
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY --from=build /app/.venv .venv
# MKL_CBWR=COMPATIBLE is the only MKL setting that applies to both Intel and AMD CPUs
ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    OMP_NUM_THREADS=4 \
    OPENBLAS_NUM_THREADS=4 \
    OPENBLAS_CORETYPE=Haswell \
    MKL_CBWR=COMPATIBLE \
    ATEN_CPU_CAPABILITY=avx2 \
    ONEDNN_MAX_CPU_ISA=AVX2

FROM train-base AS train
COPY src/ src/
COPY configs/ configs/
COPY data/download.py data/
# Downloads the data if it is missing (hash-checked), then passes all arguments on to src.run
ENTRYPOINT ["sh", "-c", "python data/download.py && exec python -m src.run --threads 4 \"$@\"", "train"]

# Same image with the CUDA build of the same PyTorch version (uv.lock only has the CPU build). ~8 GB larger.
FROM train-base AS train-gpu
RUN --mount=type=cache,target=/root/.cache/uv --mount=type=bind,from=build,source=/bin/uv,target=/bin/uv \
    UV_LINK_MODE=copy uv pip install --python .venv/bin/python \
    --index https://download.pytorch.org/whl/cu132 "torch==2.15.0+cu132"
COPY src/ src/
COPY configs/ configs/
COPY data/download.py data/
ENTRYPOINT ["sh", "-c", "python data/download.py && exec python -m src.run --threads 4 --device cuda \"$@\"", "train"]

# ---- runtime stage: same Python base, no uv, no build cache, non-root user ------------------------------
FROM python:3.12-slim
RUN useradd --create-home --uid 1000 app
WORKDIR /app
COPY --from=build /app/.venv .venv
COPY src/ src/
COPY serve/ serve/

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
