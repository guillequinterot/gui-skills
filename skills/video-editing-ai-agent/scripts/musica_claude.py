"""Musica compuesta y sintetizada por Claude con codigo propio (sub-skill video-musica, opcion 2).

Sin muestras, loops ni modelos: todo sale de senos y ruido. Tres composiciones de partida: calida, tecnologia, tranquila.
Uso (con un Python que tenga numpy y soundfile; en este PC, el de ~/.gui-skills/kokoro/venv):
  python musica_claude.py tecnologia --duracion 20 --salida musica.wav
  python musica_claude.py tecnologia --tempo 128 --tono 2 --duracion 30 --salida otra.wav
  python musica_claude.py calida --duracion 20 --cortes 2,4,6,8,10,11,12,13,14 --salida pieza.wav
--tono son semitonos (+2 sube un tono). En «calida» los acentos caen en --cortes (9 instantes: 5 planos, 4 tarjetas y logo);
--tempo cambia el pulso y los acentos siguen en los cortes. Sin --cortes se reparten de forma generica sobre la duracion.
Para una pieza nueva: copia una funcion, cambia acordes, melodia y ritmo, y registra con `musica.py recordar` lo aprobado.
"""
import argparse
import time
from pathlib import Path

import numpy as np

import musica_sinte as s


def cortes_calida(duracion, cortes=None):
    """10 instantes (0 + 9 cortes): 5 planos, 4 tarjetas y entrada del logo."""
    if cortes:
        if len(cortes) != 9 or any(b <= a for a, b in zip([0.0] + cortes, cortes)):
            raise SystemExit("--cortes: 9 instantes en segundos, crecientes y mayores que 0")
        return [0.0] + list(cortes)
    planos = [duracion * 0.58 * i / 5 for i in range(5)]
    tarjetas = [duracion * (0.58 + 0.21 * i / 4) for i in range(5)]
    return planos + tarjetas


def calida(tempo=102.3, tono=0, duracion=20.0, cortes=None):
    """Re mayor. Un acorde por plano; en las tarjetas la armonia sube y resuelve en Re al salir el logo."""
    m = s.Mesa(duracion, 1201)
    r = m.rng
    c = cortes_calida(duracion, cortes)
    if duracion < c[9] + 1.5:
        raise SystemExit("calida necesita al menos %.1f s (el logo entra en %.2f)" % (c[9] + 1.5, c[9]))
    st = 60 / tempo / 4  # semicorchea
    T = lambda nota: nota + tono
    # (bajo, voces) por tramo entre cortes
    acordes = [
        (43, [59, 62, 66, 69]),  # Gmaj9
        (45, [61, 64, 66, 71]),  # A6/9
        (42, [57, 61, 64, 69]),  # F#m7
        (47, [57, 61, 62, 66]),  # Bm9
        (43, [59, 62, 66, 69]),  # Gmaj9
        (40, [55, 59, 62, 66]),  # Em9
        (42, [57, 61, 64, 69]),  # F#m7
        (43, [59, 62, 66, 71]),  # Gmaj7
        (45, [59, 62, 64, 67]),  # A7sus
        (38, [57, 61, 64, 66]),  # Dmaj9
    ]
    fines = c[1:] + [duracion]
    for i, ((raiz, voces), ini, fin) in enumerate(zip(acordes, c, fines)):
        largo = fin - ini
        ultimo = i == len(acordes) - 1
        for v in voces:
            m.poner("colchon", ini, s.colchon(T(v), largo if not ultimo else largo - 1.2, r,
                                              corte=(600, 1900), ataque=0.02 if i == 0 else 0.18,
                                              suelta=0.45 if not ultimo else 1.2))
        # piano: acorde arpegiado muy junto en cada corte
        for k, v in enumerate(voces):
            m.poner("piano", ini + 0.014 * k, s.piano_e(T(v), min(largo, 2.2), r, 0.75), pan=-0.35 + 0.23 * k)
        if i < 5:
            m.poner("bajo", ini, s.bajo(T(raiz), st * 6, r, 0.2))
            m.poner("bajo", ini + st * 7, s.bajo(T(raiz), st * 2, r, 0.2), -4)
            m.poner("bajo", ini + st * 10, s.bajo(T(raiz + 7), st * 4, r, 0.2), -3)
        elif not ultimo:
            m.poner("bajo", ini, s.bajo(T(raiz), largo - 0.08, r, 0.2))
        else:
            m.poner("bajo", ini, s.bajo(T(raiz), 2.4, r, 0.15))

    # ritmo: suave hasta las tarjetas; alli queda solo la maraca
    for i in range(5):
        ini, fin = c[i], c[i + 1]
        pasos = int(round((fin - ini) / st))
        for p in range(pasos):
            t = ini + p * st
            if p % 2 == 0:
                m.poner("maraca", t + r.uniform(-0.004, 0.004), s.platillo(r, 0.028, 0.9 if p % 4 else 0.55, 6500),
                        pan=0.35)
            if i >= 1 and p in (0, 8):
                m.poner("bombo", t, s.bombo(r, 0.8 if p == 0 else 0.6))
            if i >= 2 and p in (4, 12):
                m.poner("chasquido", t, s.chasquido(r, 0.8), pan=-0.15)
    for k in range(int((c[9] - c[5]) / (st * 2))):
        m.poner("maraca", c[5] + k * st * 2, s.platillo(r, 0.03, 0.5 + 0.06 * k, 6500), pan=0.35)

    # melodia: (paso dentro del tramo, nota, duracion en semicorcheas)
    frases = [
        [(0, 71, 3), (3, 74, 3), (6, 78, 6), (12, 76, 3)],
        [(0, 76, 3), (3, 78, 3), (6, 81, 4), (10, 78, 2), (12, 76, 3)],
        [(0, 73, 3), (3, 76, 3), (6, 81, 6), (12, 78, 4)],
        [(0, 74, 3), (3, 73, 3), (6, 74, 3), (9, 78, 3), (12, 71, 4)],
        [(0, 78, 3), (3, 74, 3), (6, 71, 3), (9, 74, 3), (12, 76, 3)],
    ]
    for i, frase in enumerate(frases):
        for paso, nota, d in frase:
            t = c[i] + paso * st
            if t < c[i + 1] - 0.05:
                m.poner("melodia", t, s.punteo(T(nota), d * st + 0.25, r, 1.0), pan=0.12)

    # tarjetas: una nota de campana por tarjeta, cada vez mas arriba
    for i, nota in zip(range(5, 9), [79, 81, 83, 86]):
        m.poner("campana", c[i], s.campana(T(nota), 1.6, r), pan=-0.25 + 0.17 * (i - 5))
        m.poner("bombo", c[i], s.bombo(r, 0.55))
    m.poner("subida", c[9] - 1.1, s.subida(r, 1.1, 0.8))

    # cierre: Re, arpegio que se va frenando
    m.poner("bombo", c[9], s.bombo(r, 0.9))
    m.poner("platillo", c[9], s.platillo(r, 0.45, 0.55, 5000))
    t = c[9]
    for k, nota in enumerate([74, 78, 81, 85, 88]):
        m.poner("campana", t, s.campana(T(nota), min(2.2, duracion - t), r), -2, pan=-0.4 + 0.2 * k)
        t += 0.17 + 0.05 * k
    fin_frase = min(c[9] + 2.1, duracion - 1.4)
    for k, v in enumerate([50, 57, 62, 66, 69]):
        m.poner("piano", fin_frase + 0.03 * k, s.piano_e(T(v), duracion - fin_frase - 0.3, r, 0.65), pan=-0.3 + 0.15 * k)
    m.poner("melodia", fin_frase, s.punteo(T(74), 1.6, r, 0.8))

    m.pistas["melodia"] += s.eco(m.pistas["melodia"], st * 3, 0.3)
    x = s.mezclar(m, {"colchon": (-9, 0.30), "piano": (-4, 0.22), "bajo": (-6, 0.02), "bombo": (-8, 0.03),
                      "chasquido": (-4, 0.25), "maraca": (-2, 0.10), "melodia": (0, 0.25),
                      "campana": (-2, 0.40), "subida": (-8, 0.30), "platillo": (-6, 0.35)})
    x = s.filtro(x, pico=(4200, 4.0, 1.3))  # un poco de aire arriba
    return s.masterizar(x, -16.0, fundido=0.6)


def tecnologia(tempo=120.0, tono=0, duracion=20.0):
    """La menor, bombo a negras. 2 compases de entrada, cuerpo y golpe final."""
    m = s.Mesa(duracion, 2202)
    r = m.rng
    negra = 60 / tempo
    st, compas = negra / 4, negra * 4
    compases = int((duracion - 1.6) / compas)  # el golpe final cae al empezar el compas siguiente
    if compases < 4:
        raise SystemExit("tecnologia necesita mas duracion para este tempo")
    T = lambda nota: nota + tono
    prog = [(45, [57, 60, 64, 71]), (41, [57, 60, 64, 67]), (48, [55, 60, 64, 67]), (43, [55, 59, 62, 69])]
    golpes = []
    for b in range(compases):
        t0 = b * compas
        raiz, voces = prog[b % 4]
        intro = b < 2
        cuerpo = not intro
        for v in voces:
            m.poner("colchon", t0, s.colchon(T(v), compas * 0.96, r, corte=(500 + 900 * cuerpo, 1400 + 2400 * cuerpo),
                                             ataque=0.04, suelta=0.15))
        # arpegio de semicorcheas que se abre en la entrada
        orden = [0, 1, 2, 3, 2, 1, 2, 3]
        for p in range(16):
            nota = voces[orden[p % 8]] + 12 + (12 if p in (7, 15) else 0)
            brillo = 0.45 + 0.35 * (b * 16 + p) / 32 if intro else 1.1
            acento = 0.0 if p % 4 == 0 else -4.0
            m.poner("arpegio", t0 + p * st, s.punteo(T(nota), st * 1.4, r, brillo), acento,
                    pan=0.45 * np.sin(2 * np.pi * (b * 16 + p) / 24))
        for q in range(4):
            t = t0 + q * negra
            if cuerpo or (b == 1 and q < 3):
                m.poner("bombo", t, s.bombo(r, 1.0 if cuerpo else 0.6))
                golpes.append(t)
            if cuerpo:
                if q in (1, 3):
                    m.poner("chasquido", t, s.chasquido(r, 1.2))
                m.poner("charles", t + negra / 2, s.platillo(r, 0.055, 1.0, 7500), pan=0.25)
                m.poner("charles", t + st, s.platillo(r, 0.018, 0.5, 8000), pan=-0.3)
                m.poner("charles", t + 3 * st, s.platillo(r, 0.018, 0.5, 8000), pan=-0.3)
                m.poner("bajo", t + negra / 2, s.bajo(T(raiz - 12 if raiz > 44 else raiz), negra * 0.42, r, 0.7))
        if not cuerpo:
            m.poner("bajo", t0, s.bajo(T(raiz - 12 if raiz > 44 else raiz), compas * 0.9, r, 0.25), -6)
        # motivo principal desde el compas 5 (o 3 si la pieza es corta)
        if b >= (4 if compases >= 8 else 2):
            motivo = [(0, 76), (3, 81), (6, 79), (10, 76), (12, 74)] if b % 2 == 0 else [(0, 72), (3, 76), (6, 74), (11, 71)]
            for p, nota in motivo:
                m.poner("guia", t0 + p * st, s.punteo(T(nota), st * 3, r, 1.5))
                m.poner("guia", t0 + p * st, s.piano_e(T(nota), st * 2.5, r, 0.9), -7)
    m.poner("subida", compas * 2 - compas * 0.75, s.subida(r, compas * 0.75))
    final = compases * compas
    m.poner("subida", final - negra * 2, s.subida(r, negra * 2))

    # bombeo: colchon, arpegio y bajo se agachan con cada bombo
    g = np.ones(m.n)
    t = np.arange(int(negra * s.SR)) / s.SR
    forma = 1 - 0.55 * np.exp(-t / 0.09) * np.clip(t / 0.004, 0, 1)
    for tg in golpes:
        i = int(round(tg * s.SR))
        j = min(i + len(forma), m.n)
        g[i:j] = np.minimum(g[i:j], forma[:j - i])
    for nombre in ("colchon", "arpegio", "bajo"):
        m.pistas[nombre] *= g[:, None]

    # golpe final en la tonica
    m.poner("bombo", final, s.bombo(r, 1.0, 0.5))
    m.poner("chasquido", final, s.chasquido(r, 1.0))
    m.poner("platillo", final, s.platillo(r, 0.5, 0.9, 4500))
    m.poner("bajo", final, s.bajo(T(33), min(1.2, duracion - final - 0.2), r, 0.7))
    for k, v in enumerate([57, 64, 69, 71, 76]):
        m.poner("guia", final, s.piano_e(T(v), min(1.4, duracion - final - 0.4), r, 0.9), -2, pan=-0.4 + 0.2 * k)
        m.poner("colchon", final, s.colchon(T(v), 0.5, r, corte=(3000, 1200), ataque=0.005, suelta=1.0), -3)

    m.pistas["arpegio"] += s.eco(m.pistas["arpegio"], st * 3, 0.32)
    m.pistas["guia"] += s.eco(m.pistas["guia"], st * 3, 0.28)
    x = s.mezclar(m, {"colchon": (-11, 0.22), "arpegio": (-6, 0.18), "bajo": (-5, 0.0), "bombo": (-4, 0.02),
                      "chasquido": (-5, 0.20), "charles": (-6, 0.05), "guia": (-3, 0.22),
                      "subida": (-6, 0.30), "platillo": (-7, 0.35)})
    return s.masterizar(x, -16.0, fundido=0.35)


def tranquila(tempo=72.0, tono=0, duracion=20.0):
    """Do mayor, sin bateria. Deja libre la zona de la voz: registro grave-medio y hueco en 2 kHz."""
    m = s.Mesa(duracion, 3303)
    r = m.rng
    negra = 60 / tempo
    compas = negra * 4
    compases = max(2, int(round(duracion / compas)))
    compas_real = duracion / compases
    negra = compas_real / 4
    T = lambda nota: nota + tono
    prog = [(36, [52, 55, 59, 62]), (33, [52, 55, 60, 64]), (41, [52, 57, 60, 64]), (43, [50, 55, 60, 62])]
    for b in range(compases):
        t0 = b * compas_real
        ultimo = b == compases - 1
        raiz, voces = prog[0] if ultimo else prog[b % 4]
        for v in voces:
            m.poner("colchon", t0, s.colchon(T(v), compas_real * (0.6 if ultimo else 1.0), r, corte=(500, 1100),
                                             ataque=0.7 if b else 0.35, suelta=1.3))
        m.poner("bajo", t0, s.bajo(T(raiz), compas_real * (0.6 if ultimo else 0.85), r, 0.08))
        for k, v in enumerate(voces):
            m.poner("piano", t0 + 0.05 * k, s.piano_e(T(v), negra * 2.4, r, 0.45), pan=-0.3 + 0.2 * k)
        if not ultimo:
            # pocas notas sueltas, en la segunda mitad del compas
            for golpe, k in ((2.0, 2), (2.75, 3), (3.5, 1)) if b % 2 else ((2.0, 1), (3.0, 3)):
                m.poner("piano", t0 + golpe * negra, s.piano_e(T(voces[k] + 12), negra * 1.1, r, 0.35), -3,
                        pan=0.25 if k > 1 else -0.25)
    x = s.mezclar(m, {"colchon": (-8, 0.35), "piano": (-3, 0.35), "bajo": (-8, 0.02)})
    x = s.filtro(x, bajo=5000, pico=(2200, -7.0, 0.8))
    return s.masterizar(x, -20.0, fundido=1.2)


PIEZAS = {"calida": calida, "tecnologia": tecnologia, "tranquila": tranquila}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pieza", choices=list(PIEZAS))
    ap.add_argument("--tempo", type=float)
    ap.add_argument("--tono", type=int)
    ap.add_argument("--duracion", type=float)
    ap.add_argument("--cortes", help="solo calida: 9 instantes en segundos separados por comas")
    ap.add_argument("--salida", required=True, help="WAV nuevo; no sobrescribe")
    a = ap.parse_args()
    ruta = Path(a.salida)
    if ruta.exists():
        raise SystemExit(f"ya existe {ruta}: usa otro nombre")
    cambios = {k: v for k, v in (("tempo", a.tempo), ("tono", a.tono), ("duracion", a.duracion)) if v is not None}
    if a.cortes:
        if a.pieza != "calida":
            raise SystemExit("--cortes solo aplica a calida")
        cambios["cortes"] = [float(v) for v in a.cortes.split(",")]
    ini = time.perf_counter()
    x = PIEZAS[a.pieza](**cambios)
    s.guardar(ruta, x)
    lufs, lra, pico = s.medir_lufs(ruta)
    print(f"{a.pieza}: {ruta.name} {len(x) / s.SR:.3f} s, {lufs} LUFS, LRA {lra}, pico {pico} dBTP, "
          f"sintesis {time.perf_counter() - ini:.1f} s\nNadie la ha oido: que una persona la escuche antes de usarla.")


if __name__ == "__main__":
    main()
