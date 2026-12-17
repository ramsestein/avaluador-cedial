# ADR-012 — La carpeta M19 guarda el dictamen o la orientación y la firma interna, además de lo que guardan los otros módulos

| Campo | Valor |
|---|---|
| Estado | **Propuesto, pendiente de aprobación del responsable técnico** |
| Fecha | 2026-12-17 |
| Tarea | `T-032` (petición `P-006`) |
| Commit de referencia | `6cd9dcb` (pruebas en rojo de `T-032`): las citas `ruta:líneas` se refieren a ese commit |
| Requisitos y restricciones | RF-026; RF-027; RN-014; OKR-02; ADR-005 y ADR-006, que esta decisión amplía; ADR-004 |

## Contexto

`P-006` pide llevar a `main` lo que la rama del equipo (commit `d424dba`) añade. Una de esas piezas es M19, la revisión de software comercial con IA (`T-028`). A diferencia de M00–M18, M19 no escribe `informe.md`. Escribe `dictamen.md` si el resultado es un dictamen favorable y `orientacio.md` si es una orientación (`motor_cedial/__main__.py:150-154`, `artifact`). Solo el resto de estados escribe `informe.md`. La firma interna de un dictamen (`--signar-m19`) añade `dictamen-signat.md` y `signatura.json` (`motor_cedial/__main__.py:163-186`, `sign_m19`). No modifica el borrador.

El servidor solo guarda los ficheros de una lista cerrada (`portal/serveix.py:113-119`, `CARPETES`; RN-014; ADR-006). Cada carpeta de módulo admite cuatro nombres: `entrada.json`, `resultat.json`, `informe.md` y `resum.txt`. Con esa lista, el expediente del navegador no puede guardar el documento de M19 ni su firma.

## Problema

Hay que decidir dónde se guardan el documento de M19 y la firma interna, de forma que:
- el expediente del navegador evalúe y firme M19 como la línea de órdenes, con los mismos ficheros (OKR-02);
- la lista del servidor siga cerrada;
- una firma solo cuente si es la del resultado y el borrador que hay en el expediente.

## Alternativas

| Opción | Ventaja | Inconveniente |
|---|---|---|
| A. Guardar el documento de M19 como `informe.md` y no guardar la firma | La lista no cambia | Los ficheros no son los de la línea de órdenes: un dictamen se llamaría «informe» y la firma se perdería al recargar |
| B. Una carpeta aparte para la firma (`firmes/`) | La carpeta M19 no cambia de forma | La firma queda separada del dictamen que firma; hay que relacionar dos carpetas y el expediente gana una carpeta que solo usa un módulo |
| **C. Ampliar solo la lista de la carpeta `M19/`** con los nombres que escribe la línea de órdenes | Los ficheros son los mismos que fuera del navegador; la firma está junto al dictamen; los otros módulos no cambian | La lista deja de ser igual para todos los módulos |

## Decisión

Se propone la opción C:

- **`M19/` admite ocho nombres.** Son `entrada.json`, `resultat.json`, `informe.md`, `resum.txt`, `dictamen.md`, `orientacio.md`, `dictamen-signat.md` y `signatura.json`. Los demás módulos siguen con los cuatro de siempre. Cualquier otro nombre responde `404`, como fuera de la lista cerrada.
- **El documento lo decide el resultado.** El expediente guarda el documento con el nombre que corresponde a `artefacte_sortida` del resultado (`dictamen.md` u `orientacio.md`; si no, `informe.md`). Al leer las carpetas, lo busca con ese nombre. Un documento con otro nombre no cuenta, y el módulo queda pendiente de evaluar.
- **La firma la hace el motor.** La página del expediente llama a la misma función de la línea de órdenes (`--signar-m19`) en el intérprete del navegador. En el navegador no hay consola donde pedir los datos que falten, así que sin nombre, cargo, fecha de firma y confirmación no se firma.
- **La firma solo cuenta si corresponde.** `signatura.json` lleva la huella del resultado, la del borrador y la del dictamen firmado. El expediente las comprueba al guardar la firma y al leerla de las carpetas. Una firma que no corresponde no se incorpora. Volver a evaluar M19 con otra entrada quita la firma con el resultado. Si el motor vuelve a escribir el mismo resultado y el mismo dictamen, la firma se conserva.
- **El expediente guardado en un fichero lleva la firma.** Al cargarlo, el motor vuelve a evaluar la entrada y la firma vuelve si corresponde al resultado y al dictamen nuevos.

## Justificación

Es la única opción que guarda exactamente los ficheros de la línea de órdenes, la condición de OKR-02 (el navegador da los mismos bytes). La lista sigue cerrada: solo crece la de un módulo, con nombres fijos. La firma queda junto a lo que firma, y las huellas de `signatura.json` permiten comprobarla sin confiar en lo que haya en la carpeta.

## Consecuencias

- **Sin disco persistente, cada despliegue vacía la carpeta M19**, firma incluida, como el resto del expediente (`P-002`). El expediente guardado en un fichero la conserva.
- **La copia (`portal/copia.py`, RF-030) incluye los ficheros nuevos** sin cambios: recorre `serveix.CARPETES` (`portal/copia.py:73-74`).
- **El expediente pasa de 21 carpetas y 79 ficheros a 22 carpetas y 87 ficheros** (cuatro de siempre y cuatro propios en `M19/`). Restaurar una copia entera son 88 escrituras, y 176 si hay que volver atrás; una restauración y otra que vuelve atrás suman 264, por debajo de las 300 por minuto del servidor (`portal/serveix.py:226`; `tests/test_copia.py`, `test_a_whole_expedient_and_its_way_back_fit_within_the_write_limit`). Los documentos que dicen 79 ficheros o 21 carpetas los pone al día `T-034`.
- **La firma es interna y no cualificada** (`tipus_firma: confirmacio_interna_no_qualificada`). No identifica a la persona: el nombre lo escribe ella misma y la aplicación no tiene cuentas (ADR-006).
- **La prueba de humo cuenta 20 módulos** (`portal/fum.py`, `--exigeix-moduls` de 0 a 20; flujo `desplegament.yml`).
- **Otro módulo con documentos propios** tendría que ampliar su lista igual, con un ADR que lo justifique.
