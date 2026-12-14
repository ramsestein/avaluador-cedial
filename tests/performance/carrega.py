"""Mesura el rendiment de l’Avaluador CEDIAL: càrrega, estrès, concurrència i temps del motor (T-007).

    python tests/performance/carrega.py                        # tots els escenaris, tret de l’estrès
    python tests/performance/carrega.py --escenari carrega     # només un

No és cap fitxer de proves: la bateria (`python -m unittest discover -s tests`) no l’executa, perquè el
desplegament no pot dependre de temps. Els llindars són els del resum del projecte (RNF-001, RNF-003, RNF-010 i
KPI-04) i no es poden canviar des de la línia d’ordres.

Aquesta versió només diu què s’ha de mesurar: encara no mesura res.
"""

import argparse
import sys

# Escenari → què fa i contra quin llindar del resum (docs/RESUMEN_PROYECTO.md) es compara.
ESCENARIS = {
    'carrega': '20 clients alhora sobre la portada, l’estat de l’expedient i escriptures: p95 ≤ 500 ms i 0 errors '
    '(RNF-001, RNF-003)',
    'estres': '100 clients alhora: p95, errors i si /salut respon en acabar (RNF-003; sense llindar al resum)',
    'concurrencia': '20 clients escriuen el mateix fitxer mentre uns altres el llegeixen: cada lectura és un contingut '
    'sencer i el fitxer final és un d’ells (RNF-010)',
    'limit': 'amb el límit d’escriptures per defecte: el que en passa rep un 429 i el servei es recupera',
    'motor': 'cada mòdul de l’expedient sintètic per la línia d’ordres: ≤ 5 s (RNF-001)',
    'expedient': 'l’expedient complet amb l’intèrpret del navegador sota node, amb el motor carregat: ≤ 120 s (KPI-04)',
}
# Escenari → la funció que el mesura. Encara no n’hi ha cap.
MESURES: dict = {}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description='Mesura el rendiment de l’Avaluador CEDIAL.')
    parser.add_argument(
        '--escenari', action='append', choices=sorted(ESCENARIS), help='Escenari que es vol mesurar; es pot repetir.'
    )
    args = parser.parse_args(argv)
    falten = [nom for nom in args.escenari or ESCENARIS if nom not in MESURES]
    for nom in falten:
        print(f'L’escenari «{nom}» no existeix encara: no s’ha mesurat res. Hauria de mesurar: {ESCENARIS[nom]}.')
    return 2 if falten else 0


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    raise SystemExit(main())
