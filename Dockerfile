# Model and all runtime data are provisioned separately on the persistent volume.
FROM node:24-bookworm-slim AS frontend
WORKDIR /build
COPY frontend/package.json frontend/package-lock.json ./frontend/
RUN npm --prefix frontend ci --no-audit --no-fund
COPY frontend ./frontend
COPY cloud ./cloud
COPY backend ./backend
RUN touch .cloud-package
# Python is needed only for the cloud-only source transformation in this build stage.
RUN apt-get update && apt-get install -y --no-install-recommends python3 && rm -rf /var/lib/apt/lists/*
RUN python3 cloud/prepare_frontend.py /build && npm --prefix frontend run build

FROM python:3.13-slim-bookworm AS runtime
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PIP_NO_CACHE_DIR=1 \
    OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 YOLO_CONFIG_DIR=/tmp/ultralytics \
    YOLO_AUTOINSTALL=false YOLO_OFFLINE=true MPLCONFIGDIR=/tmp/matplotlib SAFESITE_DATA_DIR=/data SAFESITE_MIN_FREE_MIB=128
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 fonts-dejavu-core && rm -rf /var/lib/apt/lists/* \
    && groupadd -g 10001 safesite && useradd -u 10001 -g 10001 -M safesite
COPY cloud/requirements-linux.txt /app/cloud/requirements-linux.txt
RUN python -m pip install --only-binary=:all: -r cloud/requirements-linux.txt \
    && python -c 'import torch, cv2; assert torch.version.cuda is None'
COPY --from=frontend /build/backend/app ./backend/app
COPY backend/__init__.py ./backend/__init__.py
COPY cloud ./cloud
COPY --from=frontend /build/frontend/dist ./frontend/dist
COPY --from=frontend /build/frontend/src/locales ./frontend/src/locales
EXPOSE 8080
# Root initializes ONLY /data ownership, then entrypoint drops to UID/GID 10001 before serving.
CMD ["python", "-m", "cloud.entrypoint"]
