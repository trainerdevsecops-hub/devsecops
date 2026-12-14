FROM python:3.9-slim

WORKDIR /app

COPY src/app/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src/app/ ./app/
COPY .env ./

EXPOSE 5000

CMD ["python", "app/app.py"]