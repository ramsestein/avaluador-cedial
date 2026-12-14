<!--
Pull Request de un grupo de tareas (una fase o un incremento) hacia main.
Lo aprueba e integra el responsable técnico. Un agente de IA no integra ni aprueba su propio trabajo.
Reglas: docs/generada/reglas_desarrollo.md · AGENTS.md §4
-->

## Grupo

- **Fase o incremento:** <!-- fase/F04 · incremento/I01 -->
- **Petición:** <!-- P-nnn, con enlace a docs/peticiones/ -->
- **Requisitos que cubre:** <!-- RF-…, RNF-…, RN-…, CA-… -->

## Tareas y qué tienes que revisar

Una fila por tarea del grupo. En «Qué tienes que revisar» va, copiado, ese apartado de su log.

| Tarea | Log | Controles | Estado propuesto |
|---|---|---|---|
| <!-- T-F04-03 --> | <!-- docs/logs/T-F04-03_AAAAMMDD-HHMM.md --> | <!-- CT-17 --> | <!-- PASS / N/A / PENDING / FAIL --> |

### <!-- ID de la tarea -->

<!-- Apartado «Qué tienes que revisar» de su log, tal cual. -->

## Cambios sensibles

Autenticación, autorización, datos personales o clínicos, secretos, infraestructura y CI. **Necesitan además la revisión de otra persona** (Estándar §7.6).

- [ ] Este grupo **no** tiene cambios sensibles.
- [ ] Sí los tiene: <!-- tarea, ficheros y qué cambia -->
  - Segunda persona que los revisa: <!-- usuario -->

## Preguntas abiertas que esperan respuesta

<!-- Q-xxx de docs/PREGUNTAS.md, o «Ninguna». -->

## Comprobaciones ejecutadas

- [ ] `python -m unittest discover -s tests` — resultado: <!-- Ran N tests … OK -->
- [ ] `python scripts/qualitat.py` — resultado: <!-- cada comprobación «bé» -->
- [ ] Flujos de GitHub en verde: Proves, Qualitat, CodeQL, Portal
- [ ] Cada comportamiento nuevo tiene su prueba en rojo en un commit anterior al del código (hashes en el log de la tarea)

## Lista de revisión (Estándar §8)

La contesta quien revisa, no quien abre el Pull Request.

- [ ] ¿Cumple los requisitos?
- [ ] ¿Respeta la arquitectura?
- [ ] ¿La lógica está correctamente implementada?
- [ ] ¿Se gestionan las excepciones?
- [ ] ¿Se validan las entradas?
- [ ] ¿Se han añadido los tests necesarios?
- [ ] ¿Pasan todos los tests?
- [ ] ¿Se han generado logs adecuados?
- [ ] ¿Se mantiene la trazabilidad?
- [ ] ¿Se ha revisado el modelo de amenazas y el registro de riesgos?
- [ ] ¿Se han validado autenticación, autorización, sesiones y permisos?
- [ ] ¿Se han ejecutado los análisis de código, dependencias, secretos y configuración aplicables?
- [ ] ¿Se han revisado los hallazgos de seguridad y sus excepciones formales?
- [ ] ¿Se han identificado riesgos de seguridad?
- [ ] ¿Se han añadido dependencias innecesarias?
- [ ] ¿Se ha actualizado la documentación?
- [ ] ¿Se mantiene la compatibilidad?

La revisión incluye tanto el código generado por IA como el escrito a mano.

## Lo que no está hecho o no está verificado

<!-- Lo que queda pendiente, lo que depende de una persona y lo que no se ha podido comprobar. -->
