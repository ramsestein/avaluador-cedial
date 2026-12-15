"""Accessibilitat de les pàgines que publica el lloc (RNF-006).

Comprova el subconjunt de WCAG 2.1 AA que es pot comprovar llegint les pàgines, sense navegador:

- idioma declarat (3.1.1) i títol (2.4.2);
- text alternatiu de les imatges (1.1.1);
- nom accessible dels camps (1.3.1, 4.1.2) i dels botons i els enllaços (4.1.2, 2.4.4);
- contrast del text, 4,5:1 com a mínim (1.4.3): el de cada text de la pàgina sobre el fons que té darrere, calculat
  amb els fulls d’estil de la pàgina i la paleta de `marca/clinic.css`, en repòs, amb el ratolí a sobre, amb el
  focus i en prémer; i el de cada color que un full d’estil declara per a un text.

Les pàgines són les del constructor (`portal/construeix.py`), tal com les publica: una pàgina nova queda coberta
sense tocar aquest fitxer. Només fa servir la biblioteca estàndard (ADR-007).

El que el JavaScript escriu al formulari i al revisor (les preguntes, els fets, les evidències) també es comprova:
Node executa els scripts de la pàgina amb un DOM mínim (`tests/dom_minim.js`), hi fa el que hi faria una persona, i
la pàgina que en surt passa per les mateixes comprovacions de noms. Els grups d’opcions que escriu el formulari han
de tenir, a més, nom de grup.

Límits. No hi ha navegador. De l’HTML publicat no veu el color del text d’exemple dels camps (`placeholder`), que
el posa el navegador. Del que escriu el JavaScript, veu el que els scripts fan amb les accions de `US`, i res del
que escriurien amb el motor en marxa: el DOM mínim no l’executa. El contrast només es calcula a l’HTML publicat.
Exigeix 4,5:1 a tot el text, també al gran. Els controls es comproven amb l’aspecte d’activats: el de desactivat
és exempt. El CSS que no sap avaluar (un selector que no entén, una imatge de fons, `opacity`) el dona per
incompliment, i el que el DOM mínim no sap executar, també: no ho passa per alt.
"""

import json
import math
import re
import subprocess
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path
from typing import NamedTuple, Optional
from unittest import mock

from portal import construeix

ROOT = Path(__file__).resolve().parents[1]
HTML = ('.html', '.htm')
# El producte és en català (AGENTS.md §17): és l’idioma que ha de declarar cada pàgina.
IDIOMA = 'ca'
# Contrast mínim del text (WCAG 2.1, criteri 1.4.3, nivell AA).
LLINDAR = 4.5
# La paleta de la identitat: els seus noms acompanyen cada color als missatges.
PALETA = 'marca/clinic.css'


# --- L’arbre d’elements d’una pàgina ----------------------------------------------------------------------------

BUITS = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}
BLOCS = {
    *('address', 'article', 'aside', 'blockquote', 'details', 'div', 'dl', 'fieldset', 'figure', 'footer', 'form'),
    *('h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'header', 'hr', 'main', 'nav', 'ol', 'p', 'pre', 'section', 'table', 'ul'),
}
# Elements que HTML tanca sols quan en comença un altre: element obert → etiquetes que el tanquen.
TANCA = {
    'p': BLOCS,
    'li': {'li'},
    'dt': {'dt', 'dd'},
    'dd': {'dt', 'dd'},
    'option': {'option', 'optgroup'},
    'td': {'td', 'th', 'tr'},
    'th': {'td', 'th', 'tr'},
    'tr': {'tr'},
}


class Element:
    """Un element de la pàgina: l’etiqueta, els atributs, els fills (elements i text) i la línia on comença."""

    def __init__(self, nom, atributs, pare, linia):
        self.nom, self.atributs, self.pare, self.linia = nom, atributs, pare, linia
        self.fills = []

    def elements(self):
        """Tots els elements de dins, en l’ordre del document."""
        for fill in self.fills:
            if isinstance(fill, Element):
                yield fill
                yield from fill.elements()

    def avantpassats(self):
        """Els elements que el contenen, del més proper al més llunyà."""
        node = self.pare
        while node.pare is not None:
            yield node
            node = node.pare

    def germans(self):
        """Els elements que tenen el mateix pare, ell inclòs."""
        return [fill for fill in self.pare.fills if isinstance(fill, Element)]

    def text(self):
        """El text escrit directament dins de l’element."""
        return ''.join(fill for fill in self.fills if isinstance(fill, str))


class Arbre(HTMLParser):
    """Munta l’arbre d’elements d’una pàgina."""

    def __init__(self):
        super().__init__()
        self.document = Element('#document', {}, None, 0)
        self.obert = self.document

    def handle_starttag(self, nom, atributs):
        while nom in TANCA.get(self.obert.nom, ()):
            self.obert = self.obert.pare
        node = Element(nom, {clau: valor or '' for clau, valor in atributs}, self.obert, self.getpos()[0])
        self.obert.fills.append(node)
        if nom not in BUITS:
            self.obert = node

    def handle_endtag(self, nom):
        node = self.obert
        while node.pare is not None and node.nom != nom:
            node = node.pare
        if node.pare is not None:
            self.obert = node.pare

    def handle_data(self, text):
        self.obert.fills.append(text)


def lloc_de(node):
    """On és un element: la línia de la pàgina o, si l’ha escrit un script, l’element amb identificador que el conté."""
    if node.linia:
        return 'línia %d' % node.linia
    for conte in node.avantpassats():
        marques = [clau for clau in conte.atributs if clau == 'id' or clau.startswith('data-')]
        if marques:
            return 'dins de <%s%s>' % (
                conte.nom,
                ''.join(' %s="%s"' % (clau, conte.atributs[clau]) for clau in marques),
            )
    return 'a la pàgina'


def descriu(node):
    """Un element tal com es reconeix a la pàgina: on és, l’etiqueta i els atributs que l’identifiquen."""
    claus = ('id', 'class', 'name', 'type', 'href', 'src', 'for')
    atributs = ''.join(' %s="%s"' % (clau, node.atributs[clau]) for clau in claus if clau in node.atributs)
    return '%s, <%s%s>' % (lloc_de(node), node.nom, atributs)


# --- Fulls d’estil: regles i selectors ------------------------------------------------------------------------


class NoEntes(Exception):
    """CSS que aquesta prova no sap avaluar. Es diu: no es dona per bo."""


# El que el navegador posa per defecte i canvia el color d’un text (Chromium).
NAVEGADOR = 'a[href]{color:#0000ee} button{color:#000;background:#efefef} select,textarea{color:#000;background:#fff}'
# Regles amb blocs que no són regles d’estil de la pàgina.
SENSE_REGLES = r'@(-\w+-)?(font-face|keyframes|page|counter-style|property|media\s+(only\s+)?print)\b'
ESTATS = {'hover', 'focus', 'focus-visible', 'focus-within', 'active'}
LOGIQUES = {'not', 'is', 'where', 'has'}
# Pseudoclasses que es resolen mirant l’element. Els controls es comproven activats, que és com s’han de llegir.
ESTRUCTURALS = {
    'root': lambda node: node.pare.pare is None,
    'first-child': lambda node: node.germans()[0] is node,
    'last-child': lambda node: node.germans()[-1] is node,
    'only-child': lambda node: len(node.germans()) == 1,
    'empty': lambda node: not node.fills,
    'disabled': lambda node: False,
    'enabled': lambda node: node.nom in ('button', 'input', 'select', 'textarea'),
    'checked': lambda node: 'checked' in node.atributs or 'selected' in node.atributs,
    'link': lambda node: node.nom == 'a' and 'href' in node.atributs,
    'any-link': lambda node: node.nom == 'a' and 'href' in node.atributs,
    'visited': lambda node: False,
    'target': lambda node: False,
}
# Elements falsos que encara es poden escriure amb un sol «:».
FALSOS_ANTICS = {'before', 'after', 'first-line', 'first-letter'}
SIMPLE = re.compile(
    r'(?P<etiqueta>\*|[A-Za-z][\w-]*)|#(?P<id>[\w-]+)|\.(?P<classe>[\w-]+)'
    r'|\[\s*(?P<atribut>[\w-]+)\s*(?:(?P<operador>[~|^$*]?=)\s*["\']?(?P<valor>[^"\'\]]*)["\']?\s*)?\]'
    r'|::(?P<fals>[\w-]+)|:(?P<pseudo>[\w-]+)(?P<obre>\()?'
)
COMBINADOR = re.compile(r'\s*([>+~])\s*|\s+')
OPERADORS = {
    None: lambda valor, esperat: True,
    '=': lambda valor, esperat: valor == esperat,
    '~=': lambda valor, esperat: esperat in valor.split(),
    '|=': lambda valor, esperat: valor == esperat or valor.startswith(esperat + '-'),
    '^=': lambda valor, esperat: bool(esperat) and valor.startswith(esperat),
    '$=': lambda valor, esperat: bool(esperat) and valor.endswith(esperat),
    '*=': lambda valor, esperat: bool(esperat) and esperat in valor,
}


class Selector(NamedTuple):
    parts: list  # [(combinador amb la part anterior, [selectors simples])], d’esquerra a dreta
    fals: Optional[str]  # l’element fals que tria (before, after…), si en tria cap
    pes: tuple  # especificitat: (ids, classes, etiquetes)


class Regla(NamedTuple):
    full: str  # el full d’estil d’on surt, per als missatges
    selector: str
    selectors: Optional[list]  # None si la prova no entén el selector
    declaracions: dict  # propietat → (valor, si porta !important)
    condicional: bool  # dins de @media (que no és d’impressió), @supports…
    autor: bool  # de la pàgina, no del navegador
    ordre: int = 0


def parteix(text, separador):
    """Parteix un text pels separadors que no són dins de cometes, parèntesis ni claudàtors."""
    parts, tros, fondaria, cometa = [], '', 0, ''
    for lletra in text:
        if cometa:
            cometa = '' if lletra == cometa else cometa
        elif lletra in '"\'':
            cometa = lletra
        elif lletra in '([':
            fondaria += 1
        elif lletra in ')]':
            fondaria -= 1
        elif lletra == separador and fondaria == 0:
            parts.append(tros)
            tros = ''
            continue
        tros += lletra
    return [part.strip() for part in [*parts, tros] if part.strip()]


def blocs(css):
    """Els blocs de primer nivell d’un full d’estil: (el que hi ha davant de la clau, el que hi ha a dins)."""
    fondaria, cometa, cap, tros = 0, '', '', ''
    for lletra in css:
        if cometa:
            cometa = '' if lletra == cometa else cometa
        elif lletra in '"\'':
            cometa = lletra
        elif lletra == '{':
            fondaria += 1
            if fondaria == 1:
                cap, tros = tros.strip(), ''
                continue
        elif lletra == '}':
            fondaria -= 1
            if fondaria == 0:
                yield cap, tros
                tros = ''
                continue
        elif lletra == ';' and fondaria == 0:
            tros = ''
            continue
        tros += lletra


def declaracions_de(cos):
    """Les declaracions d’un bloc que canvien el color d’un text o el seu fons: propietat → (valor, !important)."""
    trobades = {}
    for declaracio in parteix(cos, ';'):
        propietat, dos_punts, valor = declaracio.partition(':')
        propietat = propietat.strip()
        if not propietat.startswith('--'):
            propietat = {'background-color': 'background'}.get(propietat.lower(), propietat.lower())
            if propietat not in ('color', 'background', 'background-image', 'opacity', 'content'):
                continue
        if dos_punts:
            valor, important = re.subn(r'\s*!\s*important\s*$', '', valor.strip(), flags=re.I)
            trobades[propietat] = (valor, bool(important))
    return trobades


def regles_de(css, full, autor=True, condicional=False):
    """Les regles d’un full d’estil que diuen alguna cosa del color d’un text o del seu fons.

    Les de `@media print` no es llegeixen: el contrast es comprova a la pantalla.
    """
    regles = []
    for cap, cos in blocs(re.sub(r'/\*.*?\*/', '', css, flags=re.S)):
        if cap.startswith('@'):
            if not re.match(SENSE_REGLES, cap):
                regles += regles_de(cos, full, autor, True)
            continue
        declaracions = declaracions_de(cos)
        if declaracions:
            try:
                selectors = None if '{' in cos else [compila(tros) for tros in parteix(cap, ',')]
            except NoEntes:
                selectors = None
            regles.append(Regla(full, ' '.join(cap.split()), selectors, declaracions, condicional, autor))
    return regles


def tanca(text, lloc):
    """On es tanca el parèntesi que s’ha obert just abans de `lloc`."""
    fondaria = 1
    for fi in range(lloc, len(text)):
        fondaria += {'(': 1, ')': -1}.get(text[fi], 0)
        if fondaria == 0:
            return fi
    raise NoEntes('el selector «%s»' % text)


def ordinal(argument):
    """L’argument de `:nth-child`, «an+b» → (a, b)."""
    net = argument.replace(' ', '').lower()
    trobat = re.fullmatch(r'(?:([+-]?\d*)n)?([+-]?\d+)?', {'even': '2n', 'odd': '2n+1'}.get(net, net))
    if not net or not trobat:
        raise NoEntes(':nth-child(%s)' % argument)
    pas = trobat.group(1)
    return (0 if pas is None else int(pas + '1') if pas in ('', '+', '-') else int(pas)), int(trobat.group(2) or 0)


def pseudoclasse(nom, argument):
    """Una pseudoclasse llegida: ('pseudo', nom, l’argument ja preparat)."""
    if nom in LOGIQUES and argument.strip():
        return ('pseudo', nom, [compila(tros) for tros in parteix(argument, ',')])
    if nom == 'nth-child':
        return ('pseudo', nom, ordinal(argument))
    if (nom in ESTATS or nom in ESTRUCTURALS) and not argument:
        return ('pseudo', nom, None)
    raise NoEntes('la pseudoclasse :%s' % nom)


def pes_de(simple):
    """L’especificitat d’un selector simple: (ids, classes, etiquetes)."""
    tipus, nom, extra = simple
    if tipus == 'pseudo' and nom in LOGIQUES:
        return (0, 0, 0) if nom == 'where' else max(selector.pes for selector in extra)
    return {'id': (1, 0, 0), 'etiqueta': (0, 0, int(nom != '*'))}.get(tipus, (0, 1, 0))


def compila(text):
    """Llegeix un selector, com `main > p a:not(.button)::before`. Si no l’entén, `NoEntes`."""
    parts, simples, combinador, fals, lloc = [], [], ' ', None, 0
    while lloc < len(text):
        salt = COMBINADOR.match(text, lloc)
        trobat = SIMPLE.match(text, lloc)
        if salt and simples and not fals:
            parts.append((combinador, simples))
            simples, combinador, lloc = [], salt.group(1) or ' ', salt.end()
            continue
        if not trobat or fals:
            raise NoEntes('el selector «%s»' % text)
        lloc = trobat.end()
        nom = trobat.group('pseudo')
        if trobat.group('fals') or (nom or '').lower() in FALSOS_ANTICS:
            fals = (trobat.group('fals') or nom).lower()
        elif nom:
            fi = tanca(text, lloc) if trobat.group('obre') else lloc - 1
            simples.append(pseudoclasse(nom.lower(), text[lloc:fi]))
            lloc = fi + 1
        elif trobat.group('atribut'):
            simples.append(('atribut', trobat.group('atribut').lower(), trobat.group('operador', 'valor')))
        else:
            tipus = trobat.lastgroup
            valor = trobat.group(tipus)
            simples.append((tipus, valor.lower() if tipus == 'etiqueta' else valor, None))
    if not simples and not fals:
        raise NoEntes('el selector «%s»' % text)
    parts.append((combinador, simples))
    pesos = [pes_de(simple) for _, grup in parts for simple in grup] + [(0, 0, int(bool(fals)))]
    return Selector(parts, fals, tuple(map(sum, zip(*pesos))))


def simple_encaixa(node, simple, estats):
    """Si l’element compleix un selector simple: etiqueta, id, classe, atribut o pseudoclasse."""
    tipus, nom, extra = simple
    if tipus == 'etiqueta':
        return nom in ('*', node.nom)
    if tipus == 'id':
        return node.atributs.get('id') == nom
    if tipus == 'classe':
        return nom in node.atributs.get('class', '').split()
    if tipus == 'atribut':
        # Com la pseudoclasse :disabled: els controls es comproven activats.
        valor = None if nom == 'disabled' else node.atributs.get(nom)
        return valor is not None and OPERADORS[extra[0]](valor, extra[1])
    if nom in ESTATS:
        return nom in estats
    if nom == 'has':
        return any(encaixa(dins, selector.parts, estats) for dins in node.elements() for selector in extra)
    if nom in LOGIQUES:
        return any(encaixa(node, selector.parts, estats) for selector in extra) != (nom == 'not')
    if nom == 'nth-child':
        passos = node.germans().index(node) + 1 - extra[1]
        return passos == 0 if extra[0] == 0 else passos % extra[0] == 0 and passos // extra[0] >= 0
    return ESTRUCTURALS[nom](node)


def veins(node, combinador):
    """Els elements on pot continuar un selector cap a l’esquerra, segons el combinador."""
    if combinador == ' ':
        return list(node.avantpassats())
    if combinador == '>':
        return [node.pare] if node.pare.pare is not None else []
    germans = node.germans()
    anteriors = germans[: germans.index(node)]
    return anteriors[-1:] if combinador == '+' else anteriors


def encaixa(node, parts, estats):
    """Si l’element és el que tria el selector, llegit de dreta a esquerra."""
    combinador, simples = parts[-1]
    if not all(simple_encaixa(node, simple, estats) for simple in simples):
        return False
    return len(parts) == 1 or any(encaixa(altre, parts[:-1], estats) for altre in veins(node, combinador))


# --- Colors i contrast ----------------------------------------------------------------------------------------

BLANC, NEGRE = (255.0, 255.0, 255.0, 1.0), (0.0, 0.0, 0.0, 1.0)
# Un fons que no és un color: no se’n pot calcular el contrast.
IMATGE = 'una imatge'
NOMS = {
    **{'white': '#ffffff', 'black': '#000000', 'transparent': '#00000000', 'gray': '#808080', 'grey': '#808080'},
    **{'silver': '#c0c0c0', 'red': '#ff0000', 'maroon': '#800000', 'yellow': '#ffff00', 'olive': '#808000'},
    **{'lime': '#00ff00', 'green': '#008000', 'aqua': '#00ffff', 'teal': '#008080', 'blue': '#0000ff'},
    **{'navy': '#000080', 'fuchsia': '#ff00ff', 'purple': '#800080', 'orange': '#ffa500'},
}


def color_de(text):
    """Un color escrit en CSS → (vermell, verd, blau, opacitat). Si no l’entén, `NoEntes`."""
    net = NOMS.get(text.strip().lower(), text.strip().lower())
    xifres = re.fullmatch(r'#([0-9a-f]{3,4}|[0-9a-f]{6}|[0-9a-f]{8})', net)
    if xifres:
        llarg = xifres.group(1) if len(xifres.group(1)) > 4 else ''.join(xifra * 2 for xifra in xifres.group(1))
        canals = [float(int(llarg[lloc : lloc + 2], 16)) for lloc in range(0, len(llarg), 2)]
        return (canals[0], canals[1], canals[2], canals[3] / 255 if len(canals) == 4 else 1.0)
    funcio = re.fullmatch(r'rgba?\(\s*([\d.]+)[\s,]+([\d.]+)[\s,]+([\d.]+)\s*(?:[,/]\s*([\d.]+)(%?)\s*)?\)', net)
    if funcio:
        opacitat = float(funcio.group(4) or 1) / (100 if funcio.group(5) else 1)
        return (*(min(255.0, float(funcio.group(canal))) for canal in (1, 2, 3)), min(1.0, opacitat))
    raise NoEntes('el color «%s»' % text.strip())


def luminancia(color):
    """La luminància relativa d’un color, segons WCAG 2.1."""

    def lineal(canal):
        canal /= 255
        return canal / 12.92 if canal <= 0.03928 else ((canal + 0.055) / 1.055) ** 2.4

    return 0.2126 * lineal(color[0]) + 0.7152 * lineal(color[1]) + 0.0722 * lineal(color[2])


def contrast(un, altre):
    """La raó de contrast entre dos colors opacs, d’1 a 21, segons WCAG 2.1."""
    clar, fosc = sorted((luminancia(un), luminancia(altre)), reverse=True)
    return (clar + 0.05) / (fosc + 0.05)


def sobre(damunt, sota):
    """El color que es veu quan `damunt`, amb la seva opacitat, es pinta sobre `sota`, que és opac."""
    if damunt[3] >= 1:
        return damunt
    return (*(damunt[canal] * damunt[3] + sota[canal] * (1 - damunt[3]) for canal in range(3)), 1.0)


def codi(color):
    return '#%02x%02x%02x' % tuple(round(canal) for canal in color[:3])


def resol(valor, propies):
    """Posa el valor de cada `var(--nom)` o, si la propietat no hi és, l’alternativa que porti."""

    def canvia(trobat):
        nom, _, alternativa = trobat.group(1).partition(',')
        if nom.strip() not in propies and not alternativa.strip():
            raise NoEntes('var(%s), que no té valor' % nom.strip())
        return propies.get(nom.strip(), alternativa)

    for _ in range(20):
        if 'var(' not in valor:
            return valor.strip()
        valor = re.sub(r'var\(([^()]*)\)', canvia, valor)
    raise NoEntes('«%s», que no s’acaba de resoldre' % valor)


def fons_de(valor):
    """El fons que posa un valor de `background`: un color, None si no en posa cap, o IMATGE."""
    net = valor.strip().lower()
    if re.search(r'url\(|gradient\(|image\(|image-set\(', net):
        return IMATGE
    for tros in parteix(net, ' '):
        try:
            return color_de(tros)
        except NoEntes:
            continue
    if '(' in net or net in ('inherit', 'currentcolor'):
        raise NoEntes('el fons «%s»' % valor.strip())
    return None


def nombre(valor):
    try:
        return float(valor)
    except ValueError:
        raise NoEntes('el nombre «%s»' % valor) from None


class Estil(NamedTuple):
    color: tuple  # el color del text
    veu: object  # el color que es veu darrere del text, o IMATGE
    opacitat: float  # la de l’element multiplicada per la dels que el contenen
    propies: dict  # propietats personalitzades (--nom), que s’hereten


# El que hi ha abans de qualsevol regla: text negre sobre el blanc del navegador.
LLENC = Estil(NEGRE, BLANC, 1.0, {})


def estil(declarat, pare):
    """L’estil d’un element, a partir del que li declaren les regles i del que hereta de qui el conté."""
    propies = {**pare.propies, **{nom: valor for nom, valor in declarat.items() if nom.startswith('--')}}
    color = resol(declarat.get('color', 'inherit'), propies).lower()
    if color in ('inherit', 'currentcolor', 'unset', 'revert'):
        color = pare.color
    else:
        color = NEGRE if color == 'initial' else color_de(color)
    fons = fons_de(resol(declarat.get('background', 'none'), propies))
    if resol(declarat.get('background-image', 'none'), propies).lower() != 'none':
        fons = IMATGE
    if fons is None:
        veu = pare.veu
    elif fons is IMATGE or (pare.veu is IMATGE and fons[3] < 1):
        veu = IMATGE
    else:
        veu = sobre(fons, pare.veu)
    return Estil(color, veu, pare.opacitat * nombre(resol(declarat.get('opacity', '1'), propies)), propies)


# --- La pàgina ------------------------------------------------------------------------------------------------


class Pagina:
    """Una pàgina tal com es publica: els seus elements i les regles dels fulls d’estil que carrega.

    `origen` és el fitxer del repositori d’on surt: serveix per trobar els fulls d’estil que enllaça. Amb
    `escrita`, el text és el que han deixat els scripts: les seves línies no són les de cap fitxer, i no es diuen.
    """

    def __init__(self, nom, text, origen='', escrita=False):
        self.nom, self.text, self.origen = nom, text, origen
        arbre = Arbre()
        arbre.feed(text)
        arbre.close()
        self.elements = list(arbre.document.elements())
        for node in self.elements if escrita else ():
            node.linia = 0
        self.ids = {node.atributs['id']: node for node in reversed(self.elements) if 'id' in node.atributs}
        self.regles = [regla._replace(ordre=ordre) for ordre, regla in enumerate(self.fulls())]

    def fulls(self):
        """Les regles del navegador i, en l’ordre en què la pàgina els carrega, les dels seus fulls d’estil."""
        regles = regles_de(NAVEGADOR, 'navegador', autor=False)
        for node in self.elements:
            if node.atributs.get('media', '').strip().lower() == 'print':
                continue
            if node.nom == 'style':
                regles += regles_de(node.text(), (self.origen or self.nom) + ' <style>')
            elif node.nom == 'link' and 'stylesheet' in node.atributs.get('rel', '').lower().split():
                full = (ROOT / self.origen).parent.joinpath(node.atributs.get('href', '')).resolve()
                regles += regles_de(full.read_text(encoding='utf-8'), full.relative_to(ROOT).as_posix())
        return regles

    def cascada(self, node, fals, estats, condicionals):
        """El que les regles declaren per a un element, o per al seu `::before` o `::after`: propietat → valor.

        Guanya la pàgina al navegador, després el selector més específic i després la regla que ve més tard;
        l’atribut `style` guanya als selectors, i `!important` passa al davant de tot.
        """
        candidats = []
        for regla in self.regles:
            if regla.selectors is None or (regla.condicional and not condicionals):
                continue
            pesos = [tria.pes for tria in regla.selectors if tria.fals == fals and encaixa(node, tria.parts, estats)]
            if pesos:
                candidats.append(((regla.autor, max(pesos), regla.ordre), regla.declaracions))
        if fals is None and node.atributs.get('style'):
            candidats.append(((True, (math.inf,), 0), declaracions_de(node.atributs['style'])))
        guanyen = {}
        for important in (False, True):
            for _, declaracions in sorted(candidats, key=lambda candidat: candidat[0]):
                guanyen.update({nom: valor for nom, (valor, marcat) in declaracions.items() if marcat == important})
        return guanyen

    def estils(self, estats=frozenset(), condicionals=False):
        """L’estil de cada element i de cada `::before` o `::after` que escriu alguna cosa."""
        calculats = {}
        for node in self.elements:
            calculats[node] = estil(self.cascada(node, None, estats, condicionals), calculats.get(node.pare, LLENC))
            for fals in ('before', 'after'):
                declarat = self.cascada(node, fals, estats, condicionals)
                if declarat.get('content', 'none').strip().lower() not in ('none', 'normal', '""', "''"):
                    calculats[(node, fals)] = estil(declarat, calculats[node])
        return calculats


def pagines():
    """Les pàgines del lloc, tal com les publica el constructor (`portal/construeix.py`).

    Surten de les seves llistes (`PUBLICAT` i `MOTOR_PAGINA`), amb el que el lloc amb motor afegeix a algunes
    (`AFEGITS`). La portada del lloc sense motor té un altre circuit: és una pàgina més.
    """
    trobades = []
    for rel in construeix.PUBLICAT + construeix.MOTOR_PAGINA:
        if rel.endswith(HTML):
            contingut = (ROOT / rel).read_bytes()
            if rel == construeix.PORTADA:
                sense_motor = construeix.portada_sense_motor(contingut).decode('utf-8')
                trobades.append(Pagina(rel + ' (lloc sense motor)', sense_motor, rel))
            if rel in construeix.AFEGITS:
                contingut = construeix.amb_afegit(rel, contingut)
            trobades.append(Pagina(rel, contingut.decode('utf-8'), rel))
    return trobades


# --- Les comprovacions: cada una retorna el que li falta a la pàgina, en una llista ---------------------------

CAMPS = {'select', 'textarea', 'progress', 'meter'}
ROLS_DE_CAMP = {
    *('textbox', 'searchbox', 'combobox', 'listbox', 'checkbox', 'radio', 'switch', 'slider', 'spinbutton'),
    *('progressbar', 'meter'),
}
BOTONS_INPUT = {'submit', 'reset', 'button', 'image'}
# El que no és text de la pàgina: codi, estils, capçalera i dibuixos.
SENSE_TEXT = {'script', 'style', 'template', 'head', 'svg'}
# Estats en què es calcula el contrast de cada text.
ESCENARIS = {
    'en repòs': frozenset(),
    'amb el ratolí a sobre': frozenset({'hover'}),
    'amb el focus': frozenset({'focus', 'focus-visible', 'focus-within'}),
    'en prémer': frozenset(ESTATS),
}


def idioma(pagina):
    """Què li falta a la pàgina per declarar el seu idioma (WCAG 3.1.1)."""
    declarat = next((node.atributs.get('lang', '') for node in pagina.elements if node.nom == 'html'), '').strip()
    if not declarat:
        return ['<html> no declara l’idioma de la pàgina (lang)']
    if not re.fullmatch(r'[A-Za-z]{2,3}(-[A-Za-z0-9]{1,8})*', declarat) or declarat.split('-')[0].lower() != IDIOMA:
        return ['<html lang="%s"> no declara l’idioma de la pàgina, que és «%s»' % (declarat, IDIOMA)]
    return []


def titol(pagina):
    """Què li falta a la pàgina per tenir títol (WCAG 2.4.2)."""
    titols = [node for node in pagina.elements if node.nom == 'title' and node.pare.nom == 'head']
    if len(titols) != 1:
        return ['té %d <title> dins de <head>; n’hi ha d’haver un' % len(titols)]
    return [] if titols[0].text().strip() else ['el <title> és buit']


def text_accessible(node, sense=()):
    """El text que un lector de pantalla diu d’un element: el que hi ha escrit, el text alternatiu de les imatges
    i les etiquetes `aria-label` de dins. No hi compta el que és amagat ni els elements de `sense`."""
    trossos = []
    for fill in node.fills:
        if isinstance(fill, str):
            trossos.append(fill)
        elif fill.nom in sense or fill.nom in ('script', 'style', 'template') or 'hidden' in fill.atributs:
            continue
        elif fill.atributs.get('aria-hidden') != 'true':
            alternatiu = fill.atributs.get('alt', '') if fill.nom == 'img' else ''
            etiqueta = fill.atributs.get('aria-label', '').strip() or alternatiu.strip()
            trossos.append(etiqueta or text_accessible(fill, sense))
    return ' '.join(' '.join(trossos).split())


def es_camp(node):
    """Si és un camp de formulari: un control on la persona escriu o tria, o que li diu un valor."""
    tipus = node.atributs.get('type', 'text').lower()
    return (
        node.nom in CAMPS
        or (node.nom == 'input' and tipus not in BOTONS_INPUT | {'hidden'})
        or node.atributs.get('role') in ROLS_DE_CAMP
        or node.atributs.get('contenteditable', 'false').lower() in ('', 'true', 'plaintext-only')
    )


def es_boto_o_enllac(node):
    tipus = node.atributs.get('type', 'text').lower()
    return (
        node.nom == 'button'
        or (node.nom == 'summary' and node.pare.nom == 'details')
        or (node.nom == 'a' and 'href' in node.atributs)
        or (node.nom == 'input' and tipus in BOTONS_INPUT - {'image'})
        or node.atributs.get('role') in ('button', 'link')
    )


def nom_posat(pagina, node):
    """El nom que se li posa a un element des de fora: el text dels que diu `aria-labelledby`, o `aria-label`."""
    referits = [pagina.ids[ref] for ref in node.atributs.get('aria-labelledby', '').split() if ref in pagina.ids]
    return ' '.join(text_accessible(referit) for referit in referits).strip() or node.atributs.get('aria-label', '')


def nom_de(pagina, node):
    """El nom accessible d’un element, simplificat: `aria-labelledby`, `aria-label`, l’etiqueta (`label`) o el
    contingut, i `title`. El text d’exemple d’un camp (`placeholder`) no és un nom.

    Una etiqueta amb `for` és del primer element de la pàgina que té aquell identificador, com al navegador: si
    l’identificador és repetit, el camp que ve després es queda sense.
    """
    atributs = node.atributs
    candidats = [nom_posat(pagina, node)]
    if es_camp(node):
        seves = [
            etiqueta
            for etiqueta in pagina.elements
            if etiqueta.nom == 'label'
            and (etiqueta in node.avantpassats() or pagina.ids.get(etiqueta.atributs.get('for', '')) is node)
        ]
        candidats += [text_accessible(etiqueta, sense=CAMPS | {'input'}) for etiqueta in seves]
    elif node.nom == 'input':
        # A «submit» i «reset», si no hi ha `value`, el navegador hi posa un nom.
        candidats.append(atributs.get('value', 'x' if atributs.get('type', '').lower() in ('submit', 'reset') else ''))
    else:
        candidats.append(text_accessible(node))
    candidats.append(atributs.get('title', ''))
    return next((' '.join(candidat.split()) for candidat in candidats if candidat.strip()), '')


def imatges(pagina):
    """Imatges sense text alternatiu (WCAG 1.1.1). Una imatge decorativa el porta buit (`alt=""`)."""
    faltes = []
    for node in pagina.elements:
        tipus = node.atributs.get('type', '').lower()
        decorativa = node.atributs.get('role') in ('presentation', 'none') or any(
            altre.atributs.get('aria-hidden') == 'true' for altre in [node, *node.avantpassats()]
        )
        if node.nom == 'img' and 'alt' not in node.atributs:
            faltes.append(descriu(node) + ' no té text alternatiu (alt)')
        elif (node.nom == 'area' or (node.nom == 'input' and tipus == 'image')) and not nom_de(pagina, node):
            if not node.atributs.get('alt', '').strip():
                faltes.append(descriu(node) + ' no té text alternatiu (alt)')
        elif (node.nom == 'svg' or node.atributs.get('role') == 'img') and not decorativa and not nom_de(pagina, node):
            faltes.append(descriu(node) + ' no té nom ni està marcada com a decorativa (aria-hidden)')
    return faltes


def etiqueta_perduda(pagina, node):
    """Per què un camp amb etiqueta no té nom: l’etiqueta és del primer element amb aquell identificador, un altre."""
    ident = node.atributs.get('id', '')
    primer = pagina.ids.get(ident)
    etiquetat = any(altre.nom == 'label' and altre.atributs.get('for') == ident for altre in pagina.elements)
    if not ident or primer is node or not etiquetat:
        return ''
    return ': l’etiqueta for="%s" és del primer element amb aquest identificador, %s' % (ident, descriu(primer))


def camps(pagina):
    """Camps de formulari sense nom accessible (WCAG 1.3.1 i 4.1.2)."""
    sense_nom = ' no té nom accessible (label, aria-label, aria-labelledby o title)'
    sense = [node for node in pagina.elements if es_camp(node) and not nom_de(pagina, node)]
    return [descriu(node) + sense_nom + etiqueta_perduda(pagina, node) for node in sense]


def botons_i_enllacos(pagina):
    """Botons i enllaços sense text ni nom accessible (WCAG 4.1.2 i 2.4.4)."""
    sense_nom = ' no té text ni nom accessible (aria-label, aria-labelledby o title)'
    return [
        descriu(node) + sense_nom for node in pagina.elements if es_boto_o_enllac(node) and not nom_de(pagina, node)
    ]


def opcions(pagina):
    """Els grups d’opcions de la pàgina: els botons d’opció o les caselles que comparteixen `name`, si són més d’un."""
    trobats = {}
    for node in pagina.elements:
        tipus = node.atributs.get('type', '').lower()
        if node.nom == 'input' and tipus in ('radio', 'checkbox') and node.atributs.get('name'):
            trobats.setdefault((tipus, node.atributs['name']), []).append(node)
    return {clau: nodes for clau, nodes in trobats.items() if len(nodes) > 1}


def dona_nom_de_grup(pagina, node):
    """Si l’element agrupa controls i diu de què són: `fieldset` amb `legend`, o `role` de grup amb nom posat."""
    if node.nom == 'fieldset':
        return any(isinstance(fill, Element) and fill.nom == 'legend' and text_accessible(fill) for fill in node.fills)
    return node.atributs.get('role') in ('group', 'radiogroup') and bool(nom_posat(pagina, node).strip())


def grups(pagina):
    """Grups d’opcions sense nom de grup (WCAG 1.3.1 i 4.1.2): les opcions tenen nom, però no la pregunta que fan."""
    sense_nom = (
        ' no té nom de grup (fieldset amb legend, o role="group" o "radiogroup" amb aria-labelledby o aria-label)'
    )
    faltes = []
    for (_, nom), nodes in opcions(pagina).items():
        altres = [list(node.avantpassats()) for node in nodes[1:]]
        comuns = [conte for conte in nodes[0].avantpassats() if all(conte in llista for llista in altres)]
        if not any(dona_nom_de_grup(pagina, conte) for conte in comuns):
            faltes.append('%s, el grup de %d opcions «%s»%s' % (lloc_de(nodes[0]), len(nodes), nom, sense_nom))
    return faltes


def colors_de_la_paleta():
    """Els colors de la paleta de la identitat: codi → noms de les propietats que el porten."""
    noms = {}
    arrel = [regla for regla in regles_de((ROOT / PALETA).read_text(encoding='utf-8'), PALETA) if regla[1] == ':root']
    for nom, (valor, _) in arrel[0].declaracions.items():
        try:
            noms.setdefault(codi(color_de(valor)), []).append(nom)
        except NoEntes:
            continue
    return noms


def anomena(color, paleta=None):
    """Un color amb els noms que té a la paleta: «#3f7d2b (--green-dark, --ok)»."""
    noms = (colors_de_la_paleta() if paleta is None else paleta).get(codi(color), [])
    return codi(color) + (' (%s)' % ', '.join(noms) if noms else '')


def poc_contrast(vist):
    """Per què no es pot assegurar que un text es llegeix, o '' si arriba al contrast mínim."""
    if vist.veu is IMATGE:
        return 'té una imatge de fons i no se’n pot calcular el contrast'
    if vist.opacitat < 1:
        return 'és semitransparent (opacity) i no se’n pot calcular el contrast'
    text = sobre(vist.color, vist.veu)
    rao = contrast(text, vist.veu)
    if rao >= LLINDAR:
        return ''
    return 'text %s sobre fons %s, %.2f:1' % (anomena(text), anomena(vist.veu), min(round(rao, 2), LLINDAR - 0.01))


def textos(pagina, estats=frozenset(), condicionals=False):
    """Cada element amb text escrit, i cada `::before` o `::after` que n’escriu, amb l’estil amb què es veu."""
    calculats = pagina.estils(estats, condicionals)
    for node in pagina.elements:
        if any(altre.nom in SENSE_TEXT for altre in [node, *node.avantpassats()]):
            continue
        if node.text().strip():
            yield node, '', calculats[node]
        for fals in ('before', 'after'):
            if (node, fals) in calculats:
                yield node, '::' + fals, calculats[(node, fals)]


def escenaris(pagina):
    """Els estats en què la pàgina pot canviar un color: nom → (estats, amb les regles de @media)."""
    regles = [regla for regla in pagina.regles if regla.selectors is not None]
    usats = {nom for regla in regles for nom in re.findall(r':([\w-]+)', regla.selector)}
    trobats = {}
    for condicionals in [False, True] if any(regla.condicional for regla in regles) else [False]:
        for nom, estats in ESCENARIS.items():
            clau = (estats & usats, condicionals)
            trobats.setdefault(clau, nom + (', amb les regles de @media' if condicionals else ''))
    return {nom: clau for clau, nom in trobats.items()}


def contrastos(pagina):
    """Textos de la pàgina que no arriben al contrast mínim sobre el fons que tenen darrere (WCAG 1.4.3).

    Retorna (el que falla, quants textos s’han comprovat). Cada text es mira en cada estat en què la pàgina li
    pot canviar el color; el que la prova no pot calcular surt com a incompliment.
    """
    faltes, comprovats = {}, 0
    for regla in pagina.regles:
        if regla.selectors is None:
            faltes['%s: la prova no entén el selector «%s» i no en pot calcular el contrast' % regla[:2]] = []
    for nom, (estats, condicionals) in escenaris(pagina).items():
        try:
            for node, fals, vist in textos(pagina, estats, condicionals):
                comprovats += 1
                falta = poc_contrast(vist)
                if falta:
                    faltes.setdefault('%s%s: %s' % (descriu(node), fals, falta), []).append(nom)
        except NoEntes as error:
            faltes['no es pot calcular el contrast: la prova no entén %s' % error] = []
    return [falta + (' [%s]' % '; '.join(quan) if quan else '') for falta, quan in faltes.items()], comprovats


def colors_declarats(pagina):
    """Colors que un full d’estil declara per a un text i que no arriben al contrast mínim (WCAG 1.4.3).

    Cada color es compara amb el fons que la mateixa regla declara; si no en declara cap, amb el blanc, que és el
    fons més clar que pot tenir: un color que no hi arriba no serveix per a text sobre cap fons clar. No es miren
    les regles dels controls desactivats, que són exempts.
    """
    propies = pagina.cascada(pagina.elements[0], None, frozenset(), False)
    arrel = Estil(NEGRE, BLANC, 1.0, {nom: valor for nom, valor in propies.items() if nom.startswith('--')})
    declarats = [
        ('%s: %s' % regla[:2], regla.declaracions)
        for regla in pagina.regles
        if regla.autor and not re.search(r':disabled|\[disabled|aria-disabled', regla.selector)
    ]
    declarats += [
        ('%s: %s style' % (pagina.nom, descriu(node)), declaracions_de(node.atributs['style']))
        for node in pagina.elements
        if node.atributs.get('style')
    ]
    faltes = []
    for on, declaracions in declarats:
        if 'color' in declaracions:
            try:
                declarat = {nom: valor for nom, (valor, _) in declaracions.items() if nom != 'opacity'}
                falta = poc_contrast(estil(declarat, arrel))
            except NoEntes as error:
                falta = 'la prova no entén %s' % error
            if falta:
                faltes.append('%s { color: %s }: %s' % (on, declaracions['color'][0], falta))
    return faltes


# --- El que les pàgines escriuen amb JavaScript -----------------------------------------------------------------

DOM = ROOT / 'tests' / 'dom_minim.js'
SINTETIC = 'exemples/formulari-peticionari-complet-sintetic.json'
# El que fa una persona a cada pàgina perquè els scripts hi escriguin el que saben escriure: cada llista és un ús
# de la pàgina, des que s’obre, i es comprova la pàgina tal com queda al final. Les accions són les de
# `tests/dom_minim.js`.
US = {
    'formulari/index.html': [
        # Acabada d’obrir.
        [],
        # Respon, desa, carrega respostes (les de mostra i les d’un fitxer), exporta, imprimeix, esborra i continua.
        [
            {'escriu': '[name="Q-M07-via_solicitada"][value="in_house"]'},
            {'escriu': '[name="Q01"]', 'valor': 'Una solució de prova'},
            {'clic': '#save'},
            {'clic': 'button', 'text': 'Carrega el formulari sintètic'},
            {'fitxer': '#import', 'ruta': SINTETIC},
            {'clic': '#export'},
            {'clic': '#print'},
            {'clic': '#clear'},
            {'clic': 'button', 'text': 'Continua al revisor →'},
        ],
    ],
    'revisor/index.html': [
        # El formulari sencer: tots els fets, i tot el que el revisor hi pot afegir, exportar i treure.
        [
            {'fitxer': '#file', 'ruta': SINTETIC},
            {'clic': '#addEvidence'},
            {'clic': '.add-actor'},
            {'clic': '.add-role'},
            {'clic': '.copy-unit'},
            {'escriu': '#reviewer', 'valor': 'REV-01'},
            {'escriu': '#reviewDate', 'valor': '2026-01-15'},
            *({'clic': boto} for boto in ('#export', '#exportM05', '#exportM06', '#exportM04', '#save')),
            *({'clic': boto} for boto in ('#attachM05', '#pontM05', '.clear-object', '.evidence .remove')),
        ],
        # Una revisió de M04, i el motor carregant-se: aquí no arriba a respondre.
        [{'fitxer': '#file', 'ruta': 'exemples/M04/formulari-revisat-actors.json'}, {'clic': '#pontM04'}],
        # Una entrada de M06, i el motor que no es pot carregar: l’avís i el botó de tornar-ho a provar.
        [
            {'fitxer': '#file', 'ruta': 'exemples/M06/diagnostic-III.json'},
            {'clic': '#exportM06'},
            {'clic': '#pontM04'},
            {'motor': 'falla'},
            {'clic': '#pontReintenta'},
            {'motor': 'falla'},
        ],
    ],
}


def escrita(pagina, accions=()):
    """La pàgina tal com queda quan Node n’executa els scripts amb el DOM mínim i hi fa les accions.

    Retorna la pàgina i el que el DOM mínim en diu: els errors dels scripts («errors»), el que els scripts fan
    servir i ell no té («mancances») i el que la pàgina hauria fet fora d’ella mateixa («avisos»). Els scripts i
    les peticions només troben el que el lloc publica.
    """
    entrada = {
        'html': pagina.text,
        'pagina': pagina.origen or pagina.nom,
        'arrel': str(ROOT),
        'publicats': construeix.PUBLICAT + construeix.MOTOR_PAGINA,
        'fitxers': {construeix.CARPETES: construeix.SENSE_CARPETES, construeix.SERIE_REGLES: construeix.SENSE_SERIE},
        'accions': list(accions),
    }
    node = ['node', str(DOM)]
    opcions_de_text = {'capture_output': True, 'text': True, 'encoding': 'utf-8'}
    acabat = subprocess.run(node, cwd=ROOT, input=json.dumps(entrada), timeout=120, check=True, **opcions_de_text)
    informe = json.loads(acabat.stdout)
    nom = pagina.nom + ' (amb el que hi escriu el JavaScript)'
    return Pagina(nom, informe.pop('html'), pagina.origen, escrita=True), informe


# Scripts d’una pàgina mínima que té un `<div id="on">`, i el que les comprovacions hi han de trobar després que
# la persona premi aquest element: camps sense nom, botons i enllaços sense nom, i grups d’opcions sense nom.
ON = "document.getElementById('on')"
# Dues opcions d’un mateix grup, cadascuna amb la seva etiqueta, com les escriu el formulari.
DUES = """['a', 'b'].map(o => `<label><input type="radio" name="g" value="${o}">${o}</label>`).join('')"""
ESCRITS = [
    ((1, 0, 0), ON + """.innerHTML = '<textarea placeholder="Resposta"></textarea>'"""),
    ((0, 0, 0), ON + """.innerHTML = '<h3 id="t">Pregunta</h3><textarea aria-labelledby="t"></textarea>'"""),
    ((1, 0, 0), "const camp = document.createElement('input'); %s.append(camp)" % ON),
    ((0, 0, 0), "const camp = document.createElement('input'); camp.ariaLabel = 'Nom'; %s.append(camp)" % ON),
    ((0, 1, 0), ON + ".append(document.createElement('button'))"),
    ((0, 1, 0), ON + """.insertAdjacentHTML('beforeend', '<button>Desa</button><a href="#"></a>')"""),
    ((1, 0, 1), ON + """.innerHTML = '<label><input type="radio" name="g">a</label><input type="radio" name="g">'"""),
    # Les opcions tenen nom; el grup, només si el que les agrupa diu de què són.
    ((0, 0, 1), ON + ".innerHTML = " + DUES),
    ((0, 0, 1), ON + """.innerHTML = '<h3>Via</h3><div class="choices">' + %s + '</div>'""" % DUES),
    ((0, 0, 1), ON + ".innerHTML = '<fieldset>' + %s + '</fieldset>'" % DUES),
    ((0, 0, 1), ON + """.innerHTML = '<div role="group" aria-labelledby="no-hi-es">' + %s + '</div>'""" % DUES),
    ((0, 0, 0), ON + ".innerHTML = '<fieldset><legend>Via</legend>' + %s + '</fieldset>'" % DUES),
    ((0, 0, 0), ON + """.innerHTML = '<div role="radiogroup" aria-label="Via">' + %s + '</div>'""" % DUES),
    ((0, 0, 0), ON + """.innerHTML = '<h3 id="t">Via</h3><p role="group" aria-labelledby="t">' + %s + '</p>'""" % DUES),
    # Un identificador repetit: l’etiqueta és del primer element que el té, i el camp es queda sense nom.
    ((1, 0, 0), ON + """.innerHTML = '<label for="on">Nom</label><input id="on">'"""),
    ((0, 0, 0), ON + """.innerHTML = '<label for="nom">Nom</label><input id="nom">'"""),
    # El que s’escriu més tard també compta: quan la persona prem, i quan passa una estona.
    ((1, 0, 0), ON + ".onclick = () => { %s.innerHTML = '<select></select>' }" % ON),
    ((1, 0, 0), "setTimeout(() => { %s.innerHTML = '<input>' }, 500)" % ON),
]


class EscritAmbJavaScriptTests(unittest.TestCase):
    """RNF-006 també en el que el formulari i el revisor escriuen amb JavaScript (T-012; Q-059, Q-060)."""

    @classmethod
    def setUpClass(cls):
        cls.publicades = {pagina.nom: pagina for pagina in pagines()}
        cls.escrites = {rel: [escrita(cls.publicades[rel], accions) for accions in usos] for rel, usos in US.items()}

    def troba(self, rel, *comprovacions):
        """El que les comprovacions troben a la pàgina escrita, en cada ús que se’n fa.

        Abans, que la prova ha vist el que diu que ha vist: els scripts s’han executat sense cap error, no han fet
        servir res que el DOM mínim no tingui, i han escrit camps que la pàgina publicada no porta.
        """
        faltes = []
        for us, (pagina, informe) in enumerate(self.escrites[rel]):
            with self.subTest(pagina=rel, us=us):
                self.assertEqual(
                    {clau: informe[clau] for clau in ('errors', 'mancances')}, {'errors': [], 'mancances': []}
                )
                publicats = sum(1 for node in self.publicades[rel].elements if es_camp(node))
                escrits = sum(1 for node in pagina.elements if es_camp(node))
                self.assertGreater(escrits, 10 * publicats, 'els scripts no han escrit els camps que se n’esperen')
            faltes += ['%s: %s' % (pagina.nom, falta) for comprova in comprovacions for falta in comprova(pagina)]
        return faltes

    def cap(self, incompliments):
        """Falla amb la llista sencera: un incompliment per línia, amb la pàgina i l’element."""
        llista = sorted(set(incompliments))
        self.assertEqual(len(llista), 0, '%d incompliments:\n  %s' % (len(llista), '\n  '.join(llista)))

    def test_every_control_the_form_script_writes_has_an_accessible_name(self):
        self.cap(self.troba('formulari/index.html', camps, botons_i_enllacos, imatges))

    def test_every_group_of_options_the_form_script_writes_has_a_name(self):
        # Hi ha grups per comprovar: el formulari n’escriu un per cada pregunta d’opcions.
        self.assertGreater(len(opcions(self.escrites['formulari/index.html'][0][0])), 10)
        self.cap(self.troba('formulari/index.html', grups))

    def test_every_control_the_reviewer_script_writes_has_an_accessible_name(self):
        self.cap(self.troba('revisor/index.html', camps, botons_i_enllacos, imatges))

    def test_a_control_written_by_a_script_without_a_name_is_detected(self):
        for esperat, script in ESCRITS:
            with self.subTest(script=script):
                pagina, informe = escrita(minima('<div id="on"></div><script>%s</script>' % script), [{'clic': '#on'}])
                self.assertEqual((informe['errors'], informe['mancances']), ([], []))
                trobat = tuple(len(comprova(pagina)) for comprova in (camps, botons_i_enllacos, grups))
                self.assertEqual(trobat, esperat)
        # El missatge diu on és l’element: dins de quin element amb identificador, perquè no hi ha línia.
        pagina, _ = escrita(minima('<div id="on"></div><script>%s.innerHTML = "<p><input name=n></p>"</script>' % ON))
        esperat = 'dins de <div id="on">, <input name="n"> no té nom accessible'
        self.assertEqual(camps(pagina), [esperat + ' (label, aria-label, aria-labelledby o title)'])
        repetit = '<p id="on"></p><script>%s.innerHTML = "<label for=on>Nom</label><input id=on>"</script>' % ON
        esperat = 'l’etiqueta for="on" és del primer element amb aquest identificador, a la pàgina, <p id="on">'
        self.assertIn(esperat, camps(escrita(minima(repetit))[0])[0])
        # Un script que peta, o que fa servir el que el DOM mínim no té, es diu: la prova no ho dona per bo.
        _, informe = escrita(minima('<script>no_existeix()</script><script>document.title = "Segueix"</script>'))
        self.assertEqual((len(informe['errors']), informe['mancances']), (1, []))
        self.assertIn('no_existeix', informe['errors'][0])
        _, informe = escrita(minima('<script>document.body.attachShadow({mode: "open"})</script>'))
        self.assertEqual((len(informe['errors']), len(informe['mancances'])), (1, 1))
        self.assertIn('attachShadow', informe['mancances'][0])
        _, informe = escrita(minima('<p id="on"></p><script>%s.querySelector("p:nth-of-type(2)")</script>' % ON))
        self.assertIn('nth-of-type', informe['errors'][0])
        # I una acció que una persona no pot fer, també: prémer el que és amagat o desactivat, o el que no hi és.
        botons = (
            '<button id="a" hidden>A</button><p hidden><button id="b">B</button></p><button id="c" disabled>C</button>'
        )
        motius = {'#a': 'és amagat', '#b': 'és amagat', '#c': 'és desactivat', '#d': 'no hi ha cap element'}
        for boto, motiu in motius.items():
            with self.subTest(boto=boto):
                _, informe = escrita(minima(botons), [{'clic': boto}])
                self.assertEqual(len(informe['errors']), 1)
                self.assertIn(motiu, informe['errors'][0])
        _, informe = escrita(minima('<p>Sense motor</p>'), [{'motor': 'falla'}])
        self.assertIn('no té el motor engegat', informe['errors'][0])


class AccessibilitatTests(unittest.TestCase):
    """RNF-006: cap incompliment del subconjunt comprovable de WCAG 2.1 AA a les pàgines del lloc."""

    @classmethod
    def setUpClass(cls):
        cls.pagines = pagines()

    def cap(self, incompliments):
        """Falla amb la llista sencera: un incompliment per línia, amb la pàgina i l’element."""
        llista = sorted(set(incompliments))
        self.assertEqual(len(llista), 0, '%d incompliments:\n  %s' % (len(llista), '\n  '.join(llista)))

    def troba(self, comprovacio, condicio=None):
        """El que una comprovació troba a totes les pàgines. Abans, que hi ha alguna cosa per comprovar."""
        if condicio:
            self.assertTrue(any(condicio(node) for pagina in self.pagines for node in pagina.elements))
        return ['%s: %s' % (pagina.nom, falta) for pagina in self.pagines for falta in comprovacio(pagina)]

    def test_every_page_says_its_language(self):
        self.cap(self.troba(idioma))

    def test_every_page_has_a_title(self):
        self.cap(self.troba(titol))

    def test_every_image_has_a_text_alternative(self):
        self.cap(self.troba(imatges, lambda node: node.nom in ('img', 'svg')))

    def test_every_form_control_has_an_accessible_name(self):
        self.cap(self.troba(camps, es_camp))

    def test_every_button_and_link_has_a_name(self):
        self.cap(self.troba(botons_i_enllacos, es_boto_o_enllac))

    def test_the_text_colours_of_the_palette_have_enough_contrast(self):
        incompliments = []
        for pagina in self.pagines:
            faltes, comprovats = contrastos(pagina)
            # Si no hi ha cap text comprovat, la prova no ha llegit la pàgina.
            self.assertGreater(comprovats, 0, pagina.nom)
            incompliments += ['%s: %s' % (pagina.nom, falta) for falta in faltes]
        # La paleta que acompanya els missatges és la de la identitat: s’ha llegit i té colors.
        self.assertIn('--text', sum(colors_de_la_paleta().values(), []))
        self.cap(incompliments)

    def test_no_low_contrast_colour_is_used_for_text(self):
        declaren = [regla for pagina in self.pagines for regla in pagina.regles if 'color' in regla.declaracions]
        self.assertTrue(any(regla.full == PALETA for regla in declaren))
        self.cap(falta for pagina in self.pagines for falta in colors_declarats(pagina))

    def test_the_pages_checked_are_the_ones_the_site_publishes(self):
        comprovades = {pagina.nom: pagina.text for pagina in self.pagines}
        # La llista surt del constructor: totes les pàgines que publica, i la portada en les seves dues formes.
        del_constructor = {rel for rel in construeix.PUBLICAT + construeix.MOTOR_PAGINA if rel.endswith(HTML)}
        self.assertEqual(set(comprovades), del_constructor | {construeix.PORTADA + ' (lloc sense motor)'})
        self.assertIn(construeix.PORTADA, del_constructor)
        # El lloc construït de veritat no té cap pàgina que no s’hagi comprovat, amb aquest mateix text.
        with tempfile.TemporaryDirectory() as tmp:
            lloc = Path(tmp) / 'lloc'
            construeix.construeix(lloc, versio='prova', motor=False)
            escrites = sorted(path.relative_to(lloc).as_posix() for path in lloc.rglob('*') if path.suffix in HTML)
            self.assertIn(construeix.PORTADA, escrites)
            for rel in escrites:
                with self.subTest(pagina=rel):
                    publicada = (lloc / rel).read_bytes()
                    if rel in construeix.AFEGITS:
                        publicada = construeix.amb_afegit(rel, publicada)
                    self.assertIn(publicada.decode('utf-8'), comprovades.values())
        # El lloc amb motor hi afegeix les pàgines de MOTOR_PAGINA i prou: el paquet del motor no en porta cap.
        self.assertEqual([rel for rel in construeix.fitxers_motor() if rel.endswith(HTML)], [])
        # Una pàgina nova a la llista del constructor queda coberta sense tocar aquesta prova: aquí, un tros
        # d’HTML que no és una pàgina sencera, i les comprovacions ho diuen.
        with mock.patch.object(construeix, 'PUBLICAT', [construeix.SENSE_MOTOR]):
            with mock.patch.object(construeix, 'MOTOR_PAGINA', []):
                noves = pagines()
        self.assertEqual([pagina.nom for pagina in noves], [construeix.SENSE_MOTOR])
        self.assertTrue(idioma(noves[0]) and titol(noves[0]))


def minima(cos='<p>Text</p>', estils='', cap='<title>Prova</title>', lang=' lang="ca"'):
    """Una pàgina mínima, per demostrar què detecta cada comprovació."""
    return Pagina(
        'prova',
        '<!doctype html>\n<html%s><head>%s<style>%s</style></head>\n<body>%s</body></html>' % (lang, cap, estils, cos),
    )


def colors(pagina, ident='x', estats=frozenset(), fals=None):
    """El color del text i el fons que es veu darrere de l’element amb aquest id: («#rrggbb», «#rrggbb»)."""
    vist = pagina.estils(estats)[(pagina.ids[ident], fals) if fals else pagina.ids[ident]]
    return codi(sobre(vist.color, vist.veu)), codi(vist.veu)


# Casos de prova, un per línia: què es comprova | el cos de la pàgina | els seus estils | el que s’espera.
# Aquí, el color del text i el del fons que es veu darrere de l’element «x».
ESTILS_ESPERATS = """
sense cap color: negre sobre blanc | <p id="x">t</p> | p{margin:0} | #000000 #ffffff
el color s’hereta | <div class="a"><p id="x">t</p></div> | .a{color:#5e6b7e} | #5e6b7e #ffffff
el fons és el de qui el conté | <div class="a"><p><b id="x">t</b></p></div> | .a{background:#eef1f5} | #000000 #eef1f5
guanya el selector més específic | <p id="x" class="a">t</p> | #x{color:#111}.a{color:#222} | #111111 #ffffff
a igual pes, la regla que ve més tard | <p id="x" class="a b">t</p> | .b{color:#111}.a{color:#222} | #222222 #ffffff
!important passa al davant | <p id="x">t</p> | p{color:#111!important}#x{color:#222} | #111111 #ffffff
l’atribut style guanya als selectors | <p id="x" style="color:#123456">t</p> | #x{color:#222} | #123456 #ffffff
propietats personalitzades | <p id="x">t</p> | :root{--c:#141b3a;--f:var(--c)}p{color:var(--f)} | #141b3a #ffffff
l’alternativa de var() | <p id="x">t</p> | p{color:var(--no-hi-es, #263d57)} | #263d57 #ffffff
fill i germà | <div><h2>a</h2><p id="x">t</p></div> | div > h2 + p{color:#333} p{color:#444} | #333333 #ffffff
:not | <p id="x" class="no">t</p> | p:not(.no){color:#444} | #000000 #ffffff
:is | <ul><li id="x">t</li></ul> | :is(ol, ul) li{color:#333} | #333333 #ffffff
files alternes | <ul><li>a</li><li id="x">t</li></ul> | li:nth-child(even){background:#f7f9fb} | #000000 #f7f9fb
un fons semitransparent es barreja | <p id="x">t</p> | p{background:rgba(0,0,0,.5)} | #000000 #808080
un text semitransparent es barreja | <p id="x">t</p> | p{color:rgba(0,0,0,.5)} | #808080 #ffffff
background: none treu el fons | <i><b id="x">t</b></i> | b{background:#eee}i b{background:none} | #000000 #ffffff
el botó, com el posa el navegador | <button id="x">t</button> | body{color:#fff;background:#000} | #000000 #efefef
l’enllaç, com el posa el navegador | <a id="x" href="#">t</a> | body{color:#333} | #0000ee #ffffff
@media print no compta | <p id="x">t</p> | p{color:#333}@media print{p{color:#999}} | #333333 #ffffff
un control es mira activat | <button id="x" disabled>t</button> | :disabled,[disabled]{color:#999} | #000000 #efefef
un element que es tanca sol | <ul><li class="a">a<li id="x">t</ul> | .a{color:#999} | #000000 #ffffff
"""
# Aquí, una pàgina amb un sol text que no arriba al contrast mínim, i quan passa.
POC_CONTRAST = """
un color de text massa clar | <p class="a">t</p> | .a{color:#8dc971} | en repòs
un fons massa fosc per al text | <div><p class="a">t</p></div> | .a{color:#5e6b7e}div{background:#dce3ea} | en repòs
amb el ratolí a sobre | <a href="#">t</a> | a{color:#fff;background:#34506e}a:hover{background:#eee} | ratolí
amb el focus | <a class="b" href="#">t</a> | .b{color:#263d57}.b:focus{color:#b9c2ee} | amb el focus
el text que escriu ::before | <h3>t</h3> | h3::before{content:"1";color:#fff} | ::before
en una pantalla estreta | <p class="a">t</p> | @media (max-width:600px){.a{color:#b9c2ee}} | @media
un text amagat fins que es fa servir | <p class="a" hidden>t</p> | .a{color:#b9c2ee} | en repòs
"""


def taula(casos):
    """Els casos d’una taula de prova: una llista de quatre textos per línia."""
    return [[tros.strip() for tros in linia.split(' | ')] for linia in casos.strip().splitlines()]


class DeteccioTests(unittest.TestCase):
    """Cada comprovació detecta el seu incompliment en una pàgina mínima, i no en troba cap en una de correcta."""

    def test_a_correct_minimal_page_has_no_failures(self):
        pagina = minima(
            '<header><a href="#"><img src="logo.png" alt="Clínic Barcelona"></a><img src="filet.png" alt=""></header>'
            '<main><h1>Títol</h1><p class="nota">Text <a href="#fi">amb un enllaç</a>.</p>'
            '<label for="a">Nom</label><input id="a">'
            '<label>Mòdul <select><option>M05</option></select></label>'
            '<input type="search" aria-label="Cerca"><h2 id="t">Notes</h2><textarea aria-labelledby="t"></textarea>'
            '<input type="file" title="Fitxer d’entrada"><input type="hidden" name="h">'
            '<progress aria-label="Càrrega del motor"></progress>'
            '<button type="button">Desa</button><button aria-label="Tanca"><svg aria-hidden="true"></svg></button>'
            '<input type="submit"><details><summary>Més</summary></details>'
            '<svg role="img" aria-label="Gràfic"></svg><svg><title>Esquema</title></svg></main>',
            ':root{--tinta:#141b3a;--fons:#fbeff4} body{color:var(--tinta)} .nota{background:var(--fons)}'
            ' a{color:#5b62c0} button{background:#34506e;color:#fff} button:hover{background:#263d57}',
        )
        for comprovacio in (idioma, titol, imatges, camps, botons_i_enllacos, colors_declarats):
            with self.subTest(comprovacio=comprovacio.__name__):
                self.assertEqual(comprovacio(pagina), [])
        faltes, comprovats = contrastos(pagina)
        self.assertEqual((faltes, comprovats > 10), ([], True))

    def test_a_missing_or_wrong_language_is_detected(self):
        for cas, lang in [
            ('sense lang', ''),
            ('buit', ' lang=""'),
            ('un altre idioma', ' lang="es"'),
            ('mal escrit', ' lang="català"'),
        ]:
            with self.subTest(cas=cas):
                self.assertEqual(len(idioma(minima(lang=lang))), 1)
        self.assertEqual(idioma(minima(lang=' lang="ca-ES"')), [])

    def test_a_missing_or_empty_title_is_detected(self):
        for cas, cap in [
            ('sense títol', ''),
            ('buit', '<title> </title>'),
            ('dos', '<title>A</title><title>B</title>'),
        ]:
            with self.subTest(cas=cas):
                self.assertEqual(len(titol(minima(cap=cap))), 1)
        # El <title> d’un dibuix no és el de la pàgina.
        self.assertEqual(len(titol(minima('<svg><title>Dibuix</title></svg>', cap=''))), 1)

    def test_an_image_without_text_alternative_is_detected(self):
        casos = {
            '<img src="a.png">': 1,
            '<img src="a.png" alt="">': 0,
            '<input type="image" src="a.png">': 1,
            '<input type="image" src="a.png" alt="Envia">': 0,
            '<svg><path d="M0 0"/></svg>': 1,
            '<svg aria-hidden="true"><path d="M0 0"/></svg>': 0,
            '<div aria-hidden="true"><svg><path d="M0 0"/></svg></div>': 0,
            '<span role="img"></span>': 1,
        }
        for cos, esperat in casos.items():
            with self.subTest(cos=cos):
                self.assertEqual(len(imatges(minima(cos))), esperat)
        # El missatge diu on és: la línia de la pàgina i l’element.
        trobades = imatges(minima('\n<img src="a.png">'))
        self.assertEqual(trobades, ['línia 4, <img src="a.png"> no té text alternatiu (alt)'])

    def test_a_form_control_without_accessible_name_is_detected(self):
        casos = {
            '<input>': 1,
            '<input placeholder="Nom">': 1,
            '<textarea placeholder="Notes"></textarea>': 1,
            '<select><option>Un</option></select>': 1,
            '<label><select><option>Un</option></select></label>': 1,
            '<label for="altre">Nom</label><input id="a">': 1,
            '<label for="a"><span aria-hidden="true">*</span></label><input id="a">': 1,
            '<input aria-labelledby="no-hi-es">': 1,
            '<input aria-label=" ">': 1,
            '<progress></progress>': 1,
            '<div role="textbox"></div>': 1,
            '<div contenteditable></div>': 1,
            '<input type="checkbox"><span>Accepto</span>': 1,
            '<label><input type="checkbox"><span>Accepto</span></label>': 0,
            '<input type="hidden">': 0,
        }
        for cos, esperat in casos.items():
            with self.subTest(cos=cos):
                self.assertEqual(len(camps(minima(cos))), esperat)

    def test_a_button_or_link_without_name_is_detected(self):
        casos = {
            '<button></button>': 1,
            '<button><span aria-hidden="true">×</span></button>': 1,
            '<button><svg><path d="M0 0"/></svg></button>': 1,
            '<button><span hidden>Tanca</span></button>': 1,
            '<a href="x.html"></a>': 1,
            '<a href="x.html"><img src="a.png" alt=""></a>': 1,
            '<a href="x.html"><img src="a.png" alt="Inici"></a>': 0,
            '<a>sense destí no és un enllaç</a><a></a>': 0,
            '<input type="button">': 1,
            '<input type="submit" value="">': 1,
            '<input type="reset">': 0,
            '<details><summary></summary>Text</details>': 1,
            '<span role="button"></span>': 1,
            '<button title="Tanca"></button>': 0,
        }
        for cos, esperat in casos.items():
            with self.subTest(cos=cos):
                self.assertEqual(len(botons_i_enllacos(minima(cos))), esperat)

    def test_the_contrast_formula_gives_the_reference_values(self):
        def rao(un, altre):
            return contrast(color_de(un), color_de(altre))

        self.assertAlmostEqual(rao('#000', '#fff'), 21.0, places=6)
        self.assertAlmostEqual(rao('#fff', '#fff'), 1.0, places=6)
        # El gris més clar que arriba a 4,5:1 sobre blanc és #767676; #777777 ja no hi arriba.
        self.assertAlmostEqual(rao('#767676', 'white'), 4.54, places=2)
        self.assertAlmostEqual(rao('#777777', 'white'), 4.48, places=2)
        self.assertEqual(rao('#123456', '#fedcba'), rao('#fedcba', '#123456'))
        # Els valors de partida del disseny (I01, §5.6), sobre blanc.
        for color, esperat in [('#3f7d2b', 5.02), ('#141b3a', 16.83), ('#8dc971', 1.96), ('#b9c2ee', 1.75)]:
            self.assertAlmostEqual(rao(color, '#fff'), esperat, places=2)
        self.assertEqual(color_de('rgb(20, 27, 58)'), color_de('#141b3a'))
        self.assertEqual(color_de('rgba(0,0,0,.5)'), (0.0, 0.0, 0.0, 0.5))
        self.assertEqual(codi(sobre(color_de('rgba(0,0,0,.5)'), BLANC)), '#808080')

    def test_the_style_each_text_gets_is_the_one_a_browser_would_apply(self):
        for cas, cos, estils, esperat in taula(ESTILS_ESPERATS):
            with self.subTest(cas=cas):
                self.assertEqual(' '.join(colors(minima(cos, estils))), esperat)
        boto = minima(
            '<a id="x" class="b" href="#">t</a>', '.b{color:#fff;background:#34506e}.b:hover{background:#eee}'
        )
        self.assertEqual(colors(boto), ('#ffffff', '#34506e'))
        self.assertEqual(colors(boto, estats=frozenset({'hover'})), ('#ffffff', '#eeeeee'))
        pas = minima('<h3 id="x">t</h3>', 'h3{background:#fff}h3::before{content:"1";background:#34506e;color:#fff}')
        self.assertEqual(colors(pas, fals='before'), ('#ffffff', '#34506e'))

    def test_text_without_enough_contrast_is_detected(self):
        for cas, cos, estils, quan in taula(POC_CONTRAST):
            with self.subTest(cas=cas):
                faltes, _ = contrastos(minima(cos, estils))
                self.assertEqual(len(faltes), 1, faltes)
                self.assertIn(quan, faltes[0])
        # El missatge diu on és el text, quins colors són, amb el nom que tenen a la paleta, i quin contrast fan.
        faltes, comprovats = contrastos(minima('<p>bé</p>\n<p class="who">t</p>', '.who{color:#8dc971}'))
        self.assertEqual(comprovats, 2)
        self.assertEqual(
            faltes,
            ['línia 4, <p class="who">: text #8dc971 (--green) sobre fons #ffffff (--paper), 1.96:1 [en repòs]'],
        )

    def test_a_low_contrast_colour_declared_for_text_is_detected(self):
        casos = {
            '.a{color:#8dc971}': 1,
            '.a{color:var(--suau)}': 1,
            '.a{color:#fff}': 1,
            '.a{color:#fff;background:#34506e}': 0,
            '.a{color:#5e6b7e;background:#dce3ea}': 1,
            '.a::placeholder{color:#b9c2ee}': 1,
            '@media (max-width:600px){.a{color:#b9c2ee}}': 1,
            '@media print{.a{color:#b9c2ee}}': 0,
            '.a:disabled{color:#b9c2ee}': 0,
            '.a{color:inherit}': 0,
            '.a{color:#5e6b7e}': 0,
        }
        for estils, esperat in casos.items():
            with self.subTest(estils=estils):
                pagina = minima('<p>Cap element fa servir la regla</p>', ':root{--suau:#b9c2ee}' + estils)
                self.assertEqual(len(colors_declarats(pagina)), esperat)
        self.assertEqual(len(colors_declarats(minima('<p style="color:#b9c2ee">t</p>'))), 1)
        self.assertEqual(
            colors_declarats(minima(estils='.a{color:#8dc971}')),
            ['prova <style>: .a { color: #8dc971 }: text #8dc971 (--green) sobre fons #ffffff (--paper), 1.96:1'],
        )

    def test_css_the_test_cannot_evaluate_is_reported_not_ignored(self):
        casos = {
            'un selector que no entén': '.a:nth-of-type(2){color:#333}',
            'un selector mal escrit': '.a >> p{color:#333}',
            'un color que no entén': '.a{color:hsl(210 30% 20%)}',
            'una propietat sense valor': '.a{color:var(--no-hi-es)}',
            'una imatge de fons': '.a{background:linear-gradient(#fff,#000)}',
            'una imatge de fons a part': '.a{background-image:url(a.png)}',
            'un text semitransparent': '.a{opacity:.6}',
            'regles dins de regles': '.a{color:#333; p{color:#444}}',
        }
        for cas, estils in casos.items():
            with self.subTest(cas=cas):
                faltes, _ = contrastos(minima('<p class="a">t</p>', estils))
                self.assertEqual(len(faltes), 1, faltes)
        # El que no canvia cap color no fa falta entendre-ho.
        self.assertEqual(contrastos(minima('<p class="a">t</p>', '.a:nth-of-type(2){margin:0}'))[0], [])
        self.assertEqual(len(colors_declarats(minima(estils='.a{color:hsl(210 30% 20%)}'))), 1)


if __name__ == '__main__':
    unittest.main()
