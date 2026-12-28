FROM python:3.12-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY bot.py filter.py words.txt ./
RUN useradd --no-create-home botuser
USER botuser
CMD ["python", "bot.py"]
