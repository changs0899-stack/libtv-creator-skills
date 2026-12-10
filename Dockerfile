FROM python:3.11-slim

# ffmpeg + libass for render.timeline; Thai/CJK fonts so burned subtitles are not tofu.
RUN apt-get update \
 && apt-get install -y --no-install-recommends ffmpeg fonts-thai-tlwg fonts-noto-core fonts-noto-cjk fontconfig \
 && rm -rf /var/lib/apt/lists/* \
 && fc-cache -f

WORKDIR /app
COPY server ./server
COPY studio ./studio
COPY replica/libtv-replica ./replica/libtv-replica

ENV PORT=8787 HOST=0.0.0.0 STUDIO_DB=/data/studio.db STUDIO_ARTIFACTS=/data/artifacts PYTHONUNBUFFERED=1
VOLUME ["/data"]
EXPOSE 8787

HEALTHCHECK --interval=30s --timeout=5s --start-period=8s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8787/api/health', timeout=3)"

# server.app refuses to bind 0.0.0.0 without STUDIO_TOKEN.
CMD ["python", "-m", "server.app"]
