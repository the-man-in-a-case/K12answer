FROM python:3.11-slim

WORKDIR /app

# 仅装运行依赖，保持镜像小
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app

ENV DATABASE_URL=sqlite:///./app/data/guorong.db
EXPOSE 8000

# 2G 内存：单 worker
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "1"]
