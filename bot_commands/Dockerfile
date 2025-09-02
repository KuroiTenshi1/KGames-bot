FROM python:3.10-slim

WORKDIR /app

# Add environment variable to disable Python output buffering
ENV PYTHONUNBUFFERED=1

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "bot.py"]
