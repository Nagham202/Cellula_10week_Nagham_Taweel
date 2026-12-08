FROM python:3.12.9-slim

WORKDIR /app

# requirements first, so pip install stays cached when only app.py changes
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .

CMD ["python", "app.py"]
