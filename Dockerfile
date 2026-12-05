FROM python:3.11-slim

WORKDIR /app
COPY server ./server
COPY replica/libtv-replica ./replica/libtv-replica

ENV PORT=8787 HOST=0.0.0.0 STUDIO_DB=/data/studio.db
VOLUME ["/data"]
EXPOSE 8787

CMD ["python", "-m", "server.app"]
