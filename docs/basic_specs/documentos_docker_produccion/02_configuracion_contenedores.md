# Configuración de contenedores para base de datos y dependencias

## Descripción
Los contenedores permiten ejecutar bases de datos y servicios complementarios de forma aislada y reproducible. Las credenciales se leen de variables de entorno definidas fuera del repositorio; el compose falla si no están definidas (`:?`).

## Ejemplo: PostgreSQL
```yaml
services:
  db:
    image: postgres:15
    environment:
      POSTGRES_DB: clinic_db
      POSTGRES_USER: ${DB_USER:?DB_USER no definida}
      POSTGRES_PASSWORD: ${DB_PASSWORD:?DB_PASSWORD no definida}
    ports:
      - "127.0.0.1:5432:5432"   # solo accesible desde la máquina local
    volumes:
      - db_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U $${POSTGRES_USER} -d clinic_db"]
      interval: 10s
      timeout: 5s
      retries: 5

volumes:
  db_data:
```

## Ejemplo: Redis
```yaml
services:
  redis:
    image: redis:7-alpine
    ports:
      - "127.0.0.1:6379:6379"
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5
```

## Objetivo
Mantener servicios de datos y dependencias en un entorno controlado, sin credenciales versionadas y con comprobación de salud, para desarrollo local, pruebas y preproducción.
