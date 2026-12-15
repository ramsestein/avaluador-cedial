---
id: T-I01-08
fase: incremento
tipo: documentacion
titulo: "Documentación del incremento"
controles: [CT-26]
depende_de: [T-I01-05]
requisitos: []
origen: incremento
peticion: P-001            # petición que abrió el incremento (docs/peticiones/)
---

# T-I01-08 — Documentación del incremento

**Incremento:** `01` · **Etapa:** Comprobar · **Tipo:** documentación · **Cierra:** CT-26 (`docs/CHECKLIST_TECNICO.md`, en cada incremento)

## Objetivo
Documentar desde el código lo que el módulo añade: endpoints, entidades y migraciones, configuración y variables, métricas y alertas, y lo que cambia en la instalación u operación, como base de la documentación final.

## Cuándo se ejecuta
Tras la limpieza del incremento.

## Antes de empezar
- Plantilla de incremento: al abrir el incremento, el agente copia esta tarea a `tareas/pendientes/` sustituyendo `nn` por su número (`T-I01-01`, `T-I02-01`…) en el ID, el nombre del fichero y las rutas.
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-I01-05.

## Fuentes que debe leer
- Código y migraciones del incremento
- `.env.example`
- `docs/specs/incrementos/I01/`

## Salida esperada
- `docs/generada/incrementos/I01/documentacion.md`

## Criterios de aceptación
- [ ] Cada endpoint, entidad, variable, métrica y alerta nuevos citan su fuente en el código.
- [ ] Las diferencias con el diseño del incremento se listan como discordancias.
- [ ] Si cambian la instalación o la ejecución, el README está actualizado.

## Reglas de esta tarea
- Usa solo las fuentes indicadas. Cada afirmación cita su fuente (`ruta:líneas` o ID del resumen).
- Lo que no aparece en las fuentes se escribe como "No encontrado en el código ni en specs".
- No describas comportamientos que no estén implementados.

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-15 | [`T-I01-08_20261215-0051.md`](../../docs/logs/T-I01-08_20261215-0051.md) | Documentación del incremento: endpoints, entidades, variables, órdenes, métricas y alertas. portal/README.md y GUIA-VALIDACIO.md no están al día con I01: FAIL propuesto. Preguntas Q-158, Q-159. |
| 2026-12-15 | [`T-I01-08_20261215-0145`](../../docs/logs/T-I01-08_20261215-0145.md) | Segunda ejecución tras T-015 (auditoría T-I01-04, H-21): las 12 carencias de las guías del producto resueltas frente al código; propuesto PASS con reservas donde antes FAIL. Inexactitudes N-1…N-5 de lo añadido por T-015. Abierto: comentario de TEMPS_CONNEXIO en código congelado (Q-158). CT-26 PENDING. |
| 2026-12-15 | [`T-I01-08_20261215-0258`](../../docs/logs/T-I01-08_20261215-0258.md) | Tercera ejecución: recuento de diecisiete tareas y filas de T-015, T-016 y T-017 en el §1; nada más cambia. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
