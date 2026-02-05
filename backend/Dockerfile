FROM python:3.11-slim

WORKDIR /app

# 不在镜像内装 Playwright 系统依赖（当前环境 apt 易遇 Debian trixie Hash Sum mismatch）。
# 运行时 Playwright 若缺库会失败，爬虫将自动回退到同源 RSS。
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
    && playwright install chromium

COPY . .
ENV PYTHONUNBUFFERED=1
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
