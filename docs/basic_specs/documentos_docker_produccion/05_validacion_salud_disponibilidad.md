# Validación de salud y disponibilidad del entorno

## Descripción
La salud del entorno debe comprobarse para asegurar que cada servicio responde correctamente y está operativo.

## Ejemplo de health check (compose)
```yaml
healthcheck:
  test: ["CMD", "wget", "-qO-", "http://127.0.0.1:3000/health"]
  interval: 30s
  timeout: 5s
  retries: 3
  start_period: 20s
```

La herramienta usada en el `test` debe existir dentro de la imagen: las imágenes `alpine` incluyen `wget` pero no `curl`.

## Qué debe comprobar el endpoint `/health`
- Que el proceso responde (liveness).
- Que sus dependencias críticas están disponibles, p. ej. la conexión a la base de datos (readiness).
- Sin exponer información interna: devuelve un estado, no trazas ni configuración.

## Indicadores a verificar tras el despliegue
- Estado del backend.
- Conectividad con la base de datos.
- Estado del frontend.
- Disponibilidad de servicios auxiliares.
- Uso de memoria y CPU.
- Reintentos o fallos en conexiones.

## Resultado esperado
- El servicio responde correctamente.
- Los logs no muestran errores críticos.
- La aplicación está disponible para usuarios o procesos dependientes.

## Objetivo
Confirmar que el entorno se encuentra operativo y listo para producción o validación.
