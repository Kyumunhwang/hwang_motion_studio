FROM python:3.12-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONUTF8=1 \
    PIP_NO_CACHE_DIR=1

# System runtime: FFmpeg (with libass), Korean fonts (NanumGothic), Node.js 22, Chrome libs
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl ca-certificates gnupg \
    ffmpeg fonts-nanum fontconfig \
    libnss3 libnspr4 libatk1.0-0 libatk-bridge2.0-0 libcups2 libdrm2 \
    libxkbcommon0 libxcomposite1 libxdamage1 libxfixes3 libxrandr2 \
    libgbm1 libasound2 libpango-1.0-0 libcairo2 \
    && curl -fsSL https://deb.nodesource.com/setup_22.x | bash - \
    && apt-get install -y --no-install-recommends nodejs \
    && fc-cache -fv \
    && rm -rf /var/lib/apt/lists/*

# Global HyperFrames CLI + headless Chrome shell
RUN npm install -g hyperframes && hyperframes browser ensure

WORKDIR /app

COPY requirements.txt ./
RUN pip install -r requirements.txt

# Optional local Whisper (enable only on 4 GB+ RAM instances due to PyTorch size)
ARG INSTALL_WHISPER=0
RUN if [ "$INSTALL_WHISPER" = "1" ]; then pip install openai-whisper; fi

# Minimal application + editable template source packs (no 81 MB pre-rendered MP4s)
COPY motion_studio ./motion_studio
COPY generative-5-source ./generative-5-source
COPY remix-7-source ./remix-7-source
COPY immersive-61-source ./immersive-61-source
COPY MANUAL_KO.md README.md ./

RUN mkdir -p motion_studio/data motion_studio/custom_pieces motion_studio/uploads \
    motion_studio/workspace motion_studio/exports

EXPOSE 10000
CMD ["python", "-m", "motion_studio.server"]
