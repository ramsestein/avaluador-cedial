---
id: T-F07-02
fase: 7
tipo: documentacion
titulo: "Informe de escaneos de seguridad y SBOM"
controles: [CT-46, CT-47]
depende_de: [T-F06-07]
requisitos: []
origen: base
peticion: base             # viene con la plantilla; no nace de una petición
---

# T-F07-02 — Informe de escaneos de seguridad y SBOM

**Fase:** 7 · Revisión técnica y seguridad · **Tipo:** documentación · **Cierra:** CT-46, CT-47 (`docs/CHECKLIST_TECNICO.md`)

## Objetivo
Consolidar los resultados de SAST, DAST, SCA, secret scanning, escaneo de imágenes e IaC, y el SBOM con licencias y procedencia, junto con el tratamiento de cada vulnerabilidad.

## Cuándo se ejecuta
Tras `T-F06-07`, sobre el commit candidato.

## Antes de empezar
- La puerta 1 de `docs/RESUMEN_PROYECTO.md` (§17) está superada.
- Tareas de las que depende, en `tareas/terminadas/`: T-F06-07.

## Fuentes que debe leer
- Artefactos de CI
- `docs/basic_specs/ESTANDAR_DE_DESARROLLO_DE_APLICACIONES.md` §7.5, §7.6, §7.10

## Salida esperada
- `docs/generada/informe_escaneos.md`
- SBOM como artefacto de CI

## Criterios de aceptación
- [ ] Se indica herramienta, versión, commit y ejecución de cada escaneo.
- [ ] Cada vulnerabilidad tiene severidad, decisión de tratamiento y estado; no hay críticas o altas sin corrección o excepción vigente.
- [ ] Los falsos positivos están justificados.
- [ ] Las licencias son compatibles con el resumen §14.

## Reglas de esta tarea
- Usa solo las fuentes indicadas. Cada afirmación cita su fuente (`ruta:líneas` o ID del resumen).
- Lo que no aparece en las fuentes se escribe como "No encontrado en el código ni en specs".
- No describas comportamientos que no estén implementados.

## Al terminar
Sigue `AGENTS.md` §4, "Al terminar".

## Registro de ejecuciones
| Fecha | Log | Resultado propuesto |
|---|---|---|
| 2026-12-15 | [`T-F07-02_20261215-0050.md`](../../docs/logs/T-F07-02_20261215-0050.md) | Escaneos locales con herramientas reales: ruff S sin hallazgos con la configuración del proyecto, pip-audit sin vulnerabilidades, 43/43 licencias, 0 secretos en árbol e historial. CodeQL, gitleaks y ZAP sin ejecutar (rama sin subir). CT-46, CT-47 PENDING. Preguntas Q-145…Q-147. |
| 2026-12-15 | [`T-F07-02_20261215-0133`](../../docs/logs/T-F07-02_20261215-0133.md) | Correcciones de la auditoría T-F07-07 (AU-08, AU-10): el registro de excepciones existe y se enlaza; 25 uses: en los flujos; hora real del informe. CodeQL, gitleaks y ZAP siguen sin ejecutar (AU-03). CT-46 PENDING. |
| 2026-12-15 | [`T-F07-02_20261215-0213`](../../docs/logs/T-F07-02_20261215-0213.md) | E-05 remite a EX-T09, propuesta (coherencia de T-F07-07). |

## Revisión del responsable técnico
| Fecha | Decisión (terminada / vuelve a pendientes) | Comentario |
|---|---|---|
| | | |
