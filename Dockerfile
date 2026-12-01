FROM python:3.15-alpine

ENV PYTHONUNBUFFERED=1
WORKDIR /app
COPY renew.py .

CMD ["python", "renew.py"]