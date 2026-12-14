---
id: T-021
fase: 11
tipo: documentacion
titulo: "La documentación recoge los cambios de P-002: «Desa supervisió», el pipeline y el despliegue sin contraseña ni disco persistente"
controles: [CT-62, CT-78]
depende_de: [T-F11-01]
requisitos: [RF-022, RF-023, RF-027, RF-028, USR-010]
origen: proyecto
peticion: P-002
---

# T-021 — La documentación recoge los cambios de P-002

**Petición que la origina:** [`P-002`](../../docs/peticiones/P-002_20261215-0501.md) — «Corrige el botón Desa supervisió y el pipeline. No pondremos contraseña ni disco persistente.»

**Origen:** `T-019` y `T-020` cambian lo que hacen «Desa supervisió» y el pipeline en el sitio con el motor. Además, el responsable ha decidido que el entorno desplegado va sin contraseña y sin disco persistente. La documentación dice otra cosa:
- `README.md:35` y la guía de despliegue piden un volumen persistente.
- Ninguna guía dice qué supone desplegar sin contraseña ni volumen.
- `Q-103` espera esa respuesta.
- Las guías del producto y la documentación generada describen el pipeline como una herramienta que solo da órdenes de terminal, y «Desa supervisió» como una descarga.

## Objetivo
Que la documentación diga lo que hacen ahora las páginas y cómo está el entorno desplegado:
- **Acceso:** cualquiera que tenga la dirección puede leer, cambiar y vaciar el expediente.
- **Datos:** el expediente se pierde en cada redespliegue o reinicio.
- **Por qué:** es decisión del responsable, del 2026-12-15, con su texto literal.

## Cuándo se ejecuta
Después de `T-019` y `T-020`.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-F11-01.

## Alcance
- **Puede modificar:**
  - guías del producto: `README.md`, `portal/README.md`, `MANUAL-CEDIAL.md`, `GUIA-VALIDACIO.md`, `revisor/README.md`, `motor/README.md`, `disseny/connexions-formulari-revisor-motor.md`;
  - documentación generada: `docs/generada/diseno_funcional.md`, `docs/generada/modelo_datos.md`, `docs/generada/despliegue.md`, `docs/generada/manual_operacion.md`, `docs/generada/configuracion_entornos.md`;
  - registros: `docs/PREGUNTAS.md` (la respuesta literal de `Q-103`) y `docs/CHECKLIST_TECNICO.md` (solo la evidencia de los controles de la tarea).
- **No debe modificar:** el código, las pruebas, `docs/RESUMEN_PROYECTO.md`, `docs/basic_specs/`, `docs/specs/` (las decisiones base se cambian con una tarea de diseño), y cualquier fichero que no esté en la lista anterior.

## Fuentes que debe leer
- Los logs de `T-019` y `T-020`.
- `motor/pont.js`, `pipeline/index.html`, `railpack.json`, `portal/serveix.py` (`CARPETA_DADES`, `USUARI`, `CONTRASENYA`).
- `P-002` §2 y §6, `Q-103`.

## Comportamientos a implementar
No aplica: documentación.

## Criterios de aceptación
- [ ] Ninguna guía pide un volumen persistente ni da por hecho que el entorno desplegado tiene contraseña. Las que explican cómo ponerlos lo presentan como opcional y dicen qué pasa sin ellos.
- [ ] El README dice, en «Limitacions i riscos coneguts», que el entorno desplegado es abierto y no conserva el expediente.
- [ ] `Q-103` tiene la respuesta literal del responsable, con fecha.
- [ ] Ninguna guía ni documento generado describe «Desa supervisió» como una descarga, ni el pipeline como una herramienta solo de terminal, en el sitio con el motor.
- [ ] Los enlaces relativos de los ficheros tocados funcionan, y cada afirmación de la documentación generada cita su fuente.

## Validaciones obligatorias
```text
CEDIAL_EXIGEIX_PYODIDE=1 python -m unittest discover -s tests
python scripts/qualitat.py
```

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-15 | [`T-021_20261215-0550.md`](../../docs/logs/T-021_20261215-0550.md) | Propuesta: cumple en las guías y documentos del alcance. Recoge «Desa supervisió», el pipeline y el despliegue sin contraseña ni volumen; Q-103 con la respuesta literal (sigue ABIERTA por la parte sin responder); .env.example queda pendiente. |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
