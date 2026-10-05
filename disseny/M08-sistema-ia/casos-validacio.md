# Casos de validació M08

Les proves executables són a `tests/test_m08.py`. Utilitzen dades sintètiques, no expedients ni evidències reals.

| Escenari | Resultat esperat |
|---|---|
| Aprenentatge automàtic, autonomia, objectiu, inferència i sortida amb influència | `sistema_ia` |
| Sistema de lògica/coneixement que infereix conclusions | `sistema_ia` |
| Regles explícites de persones sense inferència | `no_sistema_ia` |
| Processament bàsic sense inferència | `no_sistema_ia` |
| Sense autonomia, màquina, sortida o influència | `no_sistema_ia` quan la resta dels fets és coherent |
| Adaptabilitat desconeguda | No bloqueja una conclusió quan els elements necessaris estan revisats |
| Optimització, predicció simple, tècnica mixta o altra | `revisio_experta` |
| Arquitectura o fet material absent/declarat | `pendent_informacio` |
| Fets contradictoris o models incomplets | `revisio_experta` o `pendent_informacio` segons el cas |
| Empremtes, metadades o estructura invàlides | Error d’entrada |
| Dues execucions idèntiques sense xarxa | Resultat idèntic, entrada intacta |
| Paquet modificat | Error d’integritat, sense regenerar el lock |

No és validació jurídica, qualificació GPAI ni dictamen CEDIAL.
