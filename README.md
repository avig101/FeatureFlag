# Proyecto: Flask + Redis + Split.io con Docker Compose

Este proyecto es un ejemplo completo de cómo levantar una aplicación **Flask** que utiliza **Redis** como base de datos y **Split.io** para feature flags, todo gestionado con **Docker Compose**.

---

## Estructura del proyecto

```
mi_app/
│── app.py
│── Dockerfile
│── docker-compose.yml
│── .env
│── requirements.txt
```

---

## 1. Código de la aplicación (`app.py`)

- Conecta a Redis usando variables de entorno.
- Inicializa Split.io con la API Key desde `.env`.
- Permite:
  - Contar visitas (`/`)
  - Reiniciar contador (`/reiniciar`)
  - Health check (`/health`)

## 2. docker-compose.yml

```yaml
version: "3.9"
services:
  web:
    build: .
    env_file:
      - .env
    ports:
      - "5000:5000"

```

---

## 3. Variables de entorno (`.env`)

```env
SPLIT_APY_KEY="" // Aqui debe colocar su key de split.io
SPLIT_FEATURE_FLAG=// Aqui debe colocar su feature flag
WEB_PORT=5000
REDIS_PORT=6379
```

## 4. Comandos útiles

### Levantar la aplicación
```bash
docker-compose up -d --build
```


