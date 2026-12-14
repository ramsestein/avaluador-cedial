# Configuración de entornos

## Objetivo

Documentar la configuración de entornos y variables para evitar errores y mantener despliegues consistentes.

## Descripción
La configuración de entornos define cómo se ejecuta la aplicación en cada entorno. Los entornos necesarios se deciden en `docs/RESUMEN_PROYECTO.md` §12; no todos los proyectos necesitan todos (Estándar §3.3).

## Ejemplo de configuración

### Entorno de desarrollo
- Node.js 20
- Base de datos local PostgreSQL en contenedor
- Variables de entorno cargadas desde un `.env` local **no versionado**
- Ejecución con hot reload

### Entorno de pruebas
- Base de datos de prueba aislada, con datos sintéticos
- Pruebas ejecutadas con cobertura
- Servicios externos simulados solo cuando no exista entorno de pruebas real

### Entorno de producción
- Secretos inyectados desde un gestor de secretos, nunca desde ficheros del repositorio
- Despliegue en servidor o nube
- Logs centralizados
- Monitorización y backups

## Ejemplo de `.env.example` (versionado)

El fichero de ejemplo solo documenta **qué** variables existen. Nunca contiene valores de secretos, ni siquiera de prueba (Estándar §9.6).

```env
# Aplicación
PORT=3000
NODE_ENV=development

# Base de datos
DB_HOST=localhost
DB_PORT=5432
DB_NAME=clinic_db
DB_USER=
DB_PASSWORD=          # valor real en el gestor de secretos o en .env local no versionado

# Autenticación
JWT_SECRET=           # generar uno por entorno; nunca reutilizar entre entornos
```

## Reglas
- `.env` está en `.gitignore`; solo se versiona `.env.example`.
- Cada entorno tiene sus propios secretos; no se comparten entre entornos.
- La aplicación falla al arrancar si falta una variable obligatoria, en lugar de usar un valor por defecto inseguro.

## Observación
La separación de entornos evita errores al desplegar y mejora la seguridad del proyecto.
