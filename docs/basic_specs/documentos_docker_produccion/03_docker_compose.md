# Fichero docker-compose.yml o equivalente

## Descripción
El archivo docker-compose permite orquestar varios servicios en una sola definición reutilizable. Los valores sensibles se toman de un `.env` no versionado o del gestor de secretos; el arranque de cada servicio espera a que sus dependencias estén sanas.

## Ejemplo
```yaml
services:
  backend:
    build: ./backend
    ports:
      - "3000:3000"
    env_file: .env          # no versionado; ver .env.example
    environment:
      NODE_ENV: production
      DB_HOST: db
      DB_PORT: 5432
    depends_on:
      db:
        condition: service_healthy
    restart: unless-stopped

  frontend:
    build: ./frontend
    ports:
      - "80:8080"
    depends_on:
      backend:
        condition: service_healthy
    restart: unless-stopped

  db:
    image: postgres:15
    environment:
      POSTGRES_DB: clinic_db
      POSTGRES_USER: ${DB_USER:?DB_USER no definida}
      POSTGRES_PASSWORD: ${DB_PASSWORD:?DB_PASSWORD no definida}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U $${POSTGRES_USER} -d clinic_db"]
      interval: 10s
      timeout: 5s
      retries: 5
    restart: unless-stopped

volumes:
  postgres_data:
```

El `HEALTHCHECK` del backend y del frontend está definido en sus Dockerfiles (ver `01_dockerfiles_backend_frontend.md`), por eso `condition: service_healthy` funciona también para ellos.

## Objetivo
Facilitar la puesta en marcha del sistema completo con un único comando, sin credenciales versionadas y con un orden de arranque basado en la salud real de cada servicio.
