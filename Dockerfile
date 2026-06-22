FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Crear directorio de datos persistente con permisos
RUN mkdir -p /data && chmod 777 /data

ENV PORT=8080
ENV DB_PATH=/data/analytics.db

EXPOSE 8080

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]
