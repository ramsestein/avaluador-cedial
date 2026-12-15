# Dockerfiles del backend, frontend y servicios auxiliares

## Descripción
Un Dockerfile define cómo construir la imagen de un servicio. Cada componente principal del sistema puede tener su propio Dockerfile.

Requisitos que cumplen estos ejemplos (Estándar §7.5 y §9.5):
- Instalación reproducible a partir del lockfile (`npm ci`).
- Ejecución con un usuario sin privilegios, nunca como root.
- `HEALTHCHECK` que comprueba la disponibilidad real.
- Imagen mínima y sin secretos; un `.dockerignore` excluye `.env`, `.git`, `node_modules` y tests.

## Ejemplo: Dockerfile para backend
```dockerfile
FROM node:20-alpine
WORKDIR /app
ENV NODE_ENV=production
COPY package.json package-lock.json ./
RUN npm ci --omit=dev
COPY --chown=node:node src ./src
USER node
EXPOSE 3000
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
  CMD wget -qO- http://127.0.0.1:3000/health || exit 1
CMD ["node", "src/server.js"]
```

## Ejemplo: Dockerfile para frontend
```dockerfile
FROM node:20-alpine AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM nginxinc/nginx-unprivileged:alpine
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
  CMD wget -qO- http://127.0.0.1:8080/ || exit 1
```

## Ejemplo: Dockerfile para servicio auxiliar (email o worker)
```dockerfile
FROM node:20-alpine
WORKDIR /app
ENV NODE_ENV=production
COPY package.json package-lock.json ./
RUN npm ci --omit=dev
COPY --chown=node:node worker ./worker
USER node
CMD ["node", "worker/index.js"]
```

## Ejemplo: `.dockerignore`
```text
.git
.env
.env.*
!.env.example
node_modules
tests
docs
```

## Objetivo
Asegurar que cada servicio puede construirse y ejecutarse de forma consistente, reproducible y segura en cualquier entorno.
