FROM python:3.11-slim

WORKDIR /app

RUN adduser --disabled-password --gecos '' appuser && chown -R appuser:appuser /app
USER appuser

COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt
ENV PATH="/root/.local/bin:/home/appuser/.local/bin:${PATH}"

COPY src/ ./src/

RUN mkdir -p /app/data && chown -R appuser:appuser /app/data

USER appuser
EXPOSE 8080

CMD ["python", "-m", "src.main"]