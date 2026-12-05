# docs/ — el Avaluador CEDIAL frente al estándar Kodex

Esta carpeta mide el proyecto contra **Kodex**, la plantilla y las normas de desarrollo de proyectos (`ailabclinic/kodex` @ `6b201fb`), y deja la documentación que esas normas piden en las rutas que ellas fijan.

**Respuesta corta: el proyecto no cumple Kodex hoy.** No nació de la plantilla y no ha pasado ninguna de sus puertas. De los 82 controles, ninguno está superado, 8 se incumplen de forma verificable y 74 están pendientes. El detalle está en [auditorias/DIAGNOSTICO_KODEX_20261206.md](auditorias/DIAGNOSTICO_KODEX_20261206.md).

## Qué es cada cosa

| Fichero o carpeta | Qué es | Estado |
|---|---|---|
| [auditorias/DIAGNOSTICO_KODEX_20261206.md](auditorias/DIAGNOSTICO_KODEX_20261206.md) | El diagnóstico: qué cumple, qué no, qué documentos existen y un plan para llegar | Para leer primero |
| [CHECKLIST_TECNICO.md](CHECKLIST_TECNICO.md) | Los 82 controles de Kodex con su situación real y su evidencia | Diagnóstico inicial |
| [RESUMEN_PROYECTO.md](RESUMEN_PROYECTO.md) | El formulario funcional de Kodex, pre-rellenado con lo que el repositorio ya dice y con 17 preguntas para los responsables | Borrador v0.1; puerta 1 no superada |
| [MATRIZ_DOCUMENTAL.md](MATRIZ_DOCUMENTAL.md) | Los 95 documentos que exige Kodex y dónde debe quedar cada uno | Copia literal de Kodex |
| [PREGUNTAS.md](PREGUNTAS.md) | Registro de preguntas `Q-xxx` de Kodex | Vacío: antes de la puerta 1 las preguntas viven en el resumen §16 |
| [generada/](generada/) | Documentación que describe **lo que hay de verdad** en el código: repositorio, arquitectura, diseño funcional, datos, interfaz, instalación, entornos, pruebas, despliegue, calidad, defectos, revisión de código, seguridad y uso de IA | Borradores |

## Cómo leer estos documentos

- **Son borradores hechos fuera del flujo de Kodex.** Los ha escrito un agente de IA el 2026-12-06 a petición de un miembro del equipo. No hay tarea, log ni aprobación de un responsable técnico detrás de ninguno, así que **no cierran ningún control**. Sirven para que la primera vez que se ejecute cada tarea de Kodex no se parta de cero.
- **Describen un commit concreto:** `4de2ff5` (rama `feat/portal-web`). Si el código cambia, hay que revisarlos.
- **Cada afirmación cita su fuente** como `ruta:líneas`. Las más de 2.900 citas se han comprobado con un script (el fichero existe y tiene esas líneas) y una muestra se ha leído a mano; no todas se han leído una por una.
- **Las valoraciones de los borradores no son estados de control.** Algunos documentos valoran criterio a criterio lo que encuentran; el estado de cada control es el de [CHECKLIST_TECNICO.md](CHECKLIST_TECNICO.md) y solo cambia con una tarea y la confirmación del responsable técnico.
- **Lo que no existe se dice.** Donde Kodex pide algo que el repositorio no tiene, el documento pone «No encontrado en el código ni en specs» en lugar de rellenarlo.
- **Están en español**, como las normas de Kodex, aunque el resto del repositorio está en catalán. Los fragmentos citados se dejan en su idioma. Es una de las preguntas abiertas (Q-015).

## Qué no se ha traído de Kodex, y por qué

No se han copiado las normas (`docs/basic_specs/`), las plantillas (`docs/prompts/`), el tablero de tareas (`tareas/`) ni el `AGENTS.md` de Kodex. Traerlos cambia la forma de trabajar de todo el equipo y de cualquier agente que abra el repositorio, que además ya tiene un `AGENTS.md` propio. Es una decisión de los responsables (pregunta Q-017 del resumen), no de quien redacta la documentación.

Por eso las referencias a «Estándar §…», «Playbook» o «`T-F00-01`» apuntan a Kodex, no a ficheros de este repositorio.

## Qué hacer ahora

1. Revisar los doce hallazgos urgentes del [diagnóstico](auditorias/DIAGNOSTICO_KODEX_20261206.md) (§4.3). No dependen de adoptar Kodex.
2. Los responsables responden las preguntas del [resumen §16](RESUMEN_PROYECTO.md). Las tres que más condicionan el resto: quién es cada responsable (Q-002), si el prototipo va a ser un servicio (Q-008) y si se adopta el flujo de Kodex (Q-017).
3. Una persona administradora protege la rama principal y activa el escaneo de secretos ([generada/repositorio.md](generada/repositorio.md) §9).
4. Con eso, el plan del diagnóstico (§7) indica el orden del resto.
