# Documentación de despliegue y ejecución local

## Descripción
La documentación de despliegue explica cómo construir y ejecutar la aplicación en contenedores.

## Ejemplo
```bash
# Construir imágenes
docker compose build

# Levantar entorno
docker compose up -d

# Ver logs
docker compose logs -f

# Parar entorno
docker compose down
```

## Contenido recomendado
- Requisitos previos.
- Variables de entorno.
- Comandos de build.
- Comandos de arranque.
- Puertos expuestos.
- Volúmenes persistentes.
- Procedimiento de limpieza y recuperación.

## Objetivo
Reducir la fricción de despliegue y facilitar la operación del sistema por cualquier miembro del equipo.
