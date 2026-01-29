FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .
COPY .env .

EXPOSE 7040

CMD ["gunicorn","--bind","0.0.0.0:7040","--workers","2","--threads","4","--worker-class","gthread","--timeout","300","--keep-alive","5","--log-level","info","--access-logfile","-","--error-logfile","-","app:app"]
