FROM python:3.11-slim
WORKDIR /app
COPY server/ ./server/
EXPOSE 5000
CMD ["python", "-m", "server.server"]
