# Python tabanlı bir imaj kullan (Ubuntu 24.04'e yakın)
FROM python:3.9-slim-buster

WORKDIR /app

# Bağımlılıkları kopyala ve yükle
COPY ./flask-app/requirements.txt . 
RUN pip install --no-cache-dir -r requirements.txt

# Flask uygulamasını kopyala
COPY ./flask-app/. . 

# React uygulamasının build klasörünü Flask'ın static klasörüne kopyala
# Bu komut, Docker build zamanında çalışır. react-app'in flask-app ile aynı seviyede olması gerekir.
COPY ./react-app/build /app/static/

EXPOSE 5000

# Flask uygulamasını SocketIO ile başlat
CMD ["python", "app.py"]