FROM python:3.12-slim 
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 

WORKDIR /app 
COPY requirementes.txt .

RUN pip install --no-cache-dri -r requirementes.txt 

COPY . .

RUN useradd --create-hom app && chown -R app /app

USER app 

EXPOSE 8080

CMD ["sh","-c","exec gunicorn --bind 0.0.0.0:${PORT:-8080} --workers 2 --threads 4 --timeout 30 config.wsgi:application"]
