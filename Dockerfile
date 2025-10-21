FROM python:3.9-slim

WORKDIR /app

COPY . .

CMD ["python3", "cli_chat_test.py"]
