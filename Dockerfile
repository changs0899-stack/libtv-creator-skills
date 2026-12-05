FROM python:3.11-slim

WORKDIR /app
COPY server ./server
COPY replica/libtv-replica ./replica/libtv-replica

ENV PORT=8787 HOST=0.0.0.0 STUDIO_DB=/data/studio.db
VOLUME ["/data"]
EXPOSE 8787

HEALTHCHECK --interval=30s --timeout=5s --start-period=8s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8787/api/health', timeout=3)"

CMD ["python", "-m", "server.app"]
