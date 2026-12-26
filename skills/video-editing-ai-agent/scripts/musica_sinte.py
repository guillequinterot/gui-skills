"""Sintetizador y masterizacion propios (numpy + soundfile; ffmpeg solo para medir LUFS). Lo usa musica_claude.py.

Sin muestras, loops ni modelos: cada sonido sale de senos y ruido generados aqui.
"""
import re
import subprocess
import tempfile
from pathlib import Path

import numpy as np

from _common import FFMPEG

SR = 48000
NOMBRES = "C C# D D# E F F# G G# A A# B".split()


def hz(midi):
    return 440.0 * 2.0 ** ((midi - 69) / 12.0)


def db(x):
    return 10.0 ** (x / 20.0)


def tiempo(seg):
    return np.arange(int(round(seg * SR))) / SR


def env(n, ataque, caida, sosten, suelta, largo):
    """ADSR. largo = segundos que se mantiene la nota antes de soltar."""
    t = np.arange(n) / SR
    a = np.clip(t / max(ataque, 1e-4), 0, 1)
    d = sosten + (1 - sosten) * np.exp(-np.maximum(t - ataque, 0) / max(caida, 1e-4))
    r = np.clip(1 - (t - largo) / max(suelta, 1e-4), 0, 1) ** 2
    return a * d * r


def filtro(x, bajo=None, alto=None, orden=2, pico=None):
    """Filtro de fase cero por FFT. bajo = pasa-bajos (Hz), alto = pasa-altos (Hz), pico = (Hz, dB, octavas)."""
    n = len(x)
    N = 1 << int(np.ceil(np.log2(n + SR // 4)))
    f = np.fft.rfftfreq(N, 1 / SR)
    H = np.ones_like(f)
    if bajo:
        H /= np.sqrt(1 + (f / bajo) ** (2 * orden))
    if alto:
        r = (f / alto) ** (2 * orden)
        H *= np.sqrt(r / (1 + r))
    if pico:
        fc, ganancia, ancho = pico
        o = np.log2(np.maximum(f, 1) / fc)
        H *= db(ganancia * np.exp(-0.5 * (o / ancho) ** 2))
    if x.ndim == 2:
        H = H[:, None]
    return np.fft.irfft(np.fft.rfft(x, N, axis=0) * H, N, axis=0)[:n]


# ---------- instrumentos (todos devuelven mono, salvo colchon) ----------

def colchon(midi, largo, rng, corte=(700, 2200), ataque=0.5, suelta=0.9):
    """Sierra aditiva con tres voces desafinadas y pasa-bajos que se abre. Devuelve estereo."""
    f = hz(midi)
    t = tiempo(largo + suelta)
    n = len(t)
    fc = corte[0] + (corte[1] - corte[0]) * np.clip(t / max(largo, 0.1), 0, 1)
    out = np.zeros((n, 2))
    for cents, pan in ((-7, -0.8), (0, 0.0), (7, 0.8)):
        fv = f * 2 ** (cents / 1200)
        fase = rng.uniform(0, 2 * np.pi)
        v = np.zeros(n)
        for k in range(1, int(min(24, 9000 / fv)) + 1):
            v += np.sin(2 * np.pi * k * fv * t + k * fase) / k / np.sqrt(1 + (k * fv / fc) ** 4)
        out[:, 0] += v * np.sqrt((1 - pan) / 2)
        out[:, 1] += v * np.sqrt((1 + pan) / 2)
    return out * env(n, ataque, 1.0, 0.85, suelta, largo)[:, None] * 0.22


def piano_e(midi, largo, rng, fuerza=0.8):
    """Piano electrico por modulacion de frecuencia."""
    f = hz(midi)
    t = tiempo(largo + 0.35)
    fase = 2 * np.pi * f * t
    indice = (1.4 * fuerza) * np.exp(-t / 0.45) + 0.15
    x = np.sin(fase + indice * np.sin(fase))
    x += 0.16 * fuerza * np.exp(-t / 0.07) * np.sin(2 * np.pi * min(f * 7.0, 9000) * t)
    x += 0.25 * np.sin(2 * np.pi * f * 1.0035 * t + rng.uniform(0, 6))
    return x * env(len(t), 0.006, max(0.35, 1.6 - midi / 80), 0.18, 0.35, largo) * 0.30 * fuerza


def punteo(midi, largo, rng, brillo=1.0):
    """Cuerda pulsada: armonicos que se apagan mas rapido cuanto mas agudos."""
    f = hz(midi)
    t = tiempo(largo + 0.25)
    x = np.zeros(len(t))
    for k in range(1, int(min(20, 12000 / f)) + 1):
        a = np.sin(np.pi * k * 0.23) / k ** (1.6 - 0.4 * brillo)
        x += a * np.exp(-t * (2.2 + 1.6 * k / brillo)) * np.sin(2 * np.pi * k * f * t * (1 + 0.00012 * k * k))
    return x * env(len(t), 0.002, 9, 1, 0.25, largo) * 0.36


def campana(midi, largo, rng):
    """Parciales inarmonicos, tipo celesta."""
    f = hz(midi)
    t = tiempo(largo)
    x = np.zeros(len(t))
    for razon, amp, dur in ((1, 1.0, 1.4), (2.001, 0.35, 0.8), (3.01, 0.12, 0.45), (4.17, 0.08, 0.25)):
        if f * razon < 16000:
            x += amp * np.exp(-t / dur) * np.sin(2 * np.pi * f * razon * t)
    return x * env(len(t), 0.003, 9, 1, min(0.4, largo / 2), largo - min(0.4, largo / 2)) * 0.22


def bajo(midi, largo, rng, mordida=0.3):
    f = hz(midi)
    t = tiempo(largo + 0.08)
    x = np.sin(2 * np.pi * f * t)
    x += mordida * np.exp(-t / 0.25) * np.sin(2 * np.pi * 2 * f * t)
    x += mordida * 0.5 * np.exp(-t / 0.15) * np.sin(2 * np.pi * 3 * f * t)
    x = np.tanh(1.4 * x) / np.tanh(1.4)
    return x * env(len(t), 0.008, 0.6, 0.6, 0.08, largo) * 0.42


def bombo(rng, fuerza=1.0, largo=0.32):
    t = tiempo(largo)
    f = 48 + 95 * np.exp(-t / 0.028)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.11)
    x[:240] += rng.standard_normal(240) * np.linspace(0.18, 0, 240)
    return x * np.clip((largo - t) / 0.03, 0, 1) * 0.75 * fuerza


def chasquido(rng, fuerza=1.0):
    """Chasquido / palmada suave: tres rafagas de ruido en banda media."""
    t = tiempo(0.22)
    e = np.zeros(len(t))
    for d in (0.0, 0.009, 0.019):
        e += np.where(t >= d, np.exp(-np.maximum(t - d, 0) / 0.012), 0)
    e += 0.5 * np.where(t >= 0.019, np.exp(-np.maximum(t - 0.019, 0) / 0.06), 0)
    return filtro(rng.standard_normal(len(t)) * e, bajo=5200, alto=1100) * 0.20 * fuerza


def platillo(rng, largo=0.05, fuerza=1.0, grave=7000):
    """Charles / maraca: ruido agudo corto."""
    t = tiempo(largo * 4)
    x = filtro(rng.standard_normal(len(t)), alto=grave, bajo=14000)
    return x * np.clip(t / 0.003, 0, 1) * np.exp(-t / largo) * 0.12 * fuerza


def subida(rng, largo, fuerza=1.0):
    """Barrido de ruido que crece hasta un golpe."""
    t = tiempo(largo)
    r = rng.standard_normal(len(t))
    capas = [filtro(r, alto=a, bajo=a * 2.2) for a in (700, 1600, 3600)]
    p = t / largo
    x = capas[0] * (1 - p) + capas[1] * np.sin(np.pi * p) + capas[2] * p
    return x * p ** 2.2 * np.clip((largo - t) / 0.015, 0, 1) * 0.16 * fuerza


# ---------- mezcla ----------

class Mesa:
    def __init__(self, dur, semilla):
        self.n = int(round(dur * SR))
        self.rng = np.random.default_rng(semilla)
        self.pistas = {}

    def poner(self, pista, t, sonido, ganancia=0.0, pan=0.0):
        buf = self.pistas.setdefault(pista, np.zeros((self.n, 2)))
        i = int(round(t * SR))
        if sonido.ndim == 1:
            ang = (pan + 1) * np.pi / 4
            sonido = np.stack([sonido * np.cos(ang), sonido * np.sin(ang)], axis=1) * np.sqrt(2)
        if i < 0:
            sonido, i = sonido[-i:], 0
        m = min(len(sonido), self.n - i)
        if m > 0:
            buf[i:i + m] += sonido[:m] * db(ganancia)


def reverb(x, rng, dur=1.8, t60=1.5, predemora=0.022):
    """Convolucion con una respuesta de sala generada (ruido que decae; los agudos, antes)."""
    t = tiempo(dur)
    ir = np.zeros((len(t), 2))
    for c in range(2):
        r = rng.standard_normal(len(t))
        grave = filtro(r, bajo=2500)
        ir[:, c] = grave * np.exp(-6.9 * t / t60) + (r - grave) * 0.5 * np.exp(-6.9 * t / (t60 * 0.45))
    ir *= np.clip(t / 0.012, 0, 1)[:, None]
    ir = np.concatenate([np.zeros((int(predemora * SR), 2)), ir])
    ir /= np.sqrt((ir ** 2).sum(axis=0))
    N = 1 << int(np.ceil(np.log2(len(x) + len(ir))))
    y = np.fft.irfft(np.fft.rfft(x, N, axis=0) * np.fft.rfft(ir, N, axis=0), N, axis=0)
    return filtro(y[:len(x)], alto=220, bajo=9000)


def eco(x, seg, ganancia=0.35, veces=3):
    y = np.zeros_like(x)
    d = int(seg * SR)
    for k in range(1, veces + 1):
        if k * d >= len(x):
            break
        copia = x[:len(x) - k * d] * ganancia ** k
        y[k * d:] += copia[:, ::-1] if k % 2 else copia
    return filtro(y, alto=300, bajo=4500)


def mezclar(mesa, ajustes):
    """ajustes[pista] = (ganancia dB, envio a reverb 0..1)."""
    seco = np.zeros((mesa.n, 2))
    envio = np.zeros((mesa.n, 2))
    for nombre, buf in mesa.pistas.items():
        g, rv = ajustes.get(nombre, (0.0, 0.1))
        seco += buf * db(g)
        envio += buf * db(g) * rv
    return seco + reverb(envio, mesa.rng)


# ---------- masterizacion y medida ----------

def limitar(x, techo_db=-2.0, suelta=0.12):
    """Limitador con anticipacion, por bloques de 1 ms."""
    b = SR // 1000
    n = len(x)
    nb = (n + b - 1) // b
    pico = np.abs(np.pad(x, ((0, nb * b - n), (0, 0)))).reshape(nb, b * 2).max(axis=1)
    g = np.minimum(1.0, db(techo_db) / np.maximum(pico, 1e-9))
    ventana = np.lib.stride_tricks.sliding_window_view(np.pad(g, (3, 6), constant_values=1.0), 10)
    g = ventana.min(axis=1)
    k = np.exp(-0.001 / suelta)
    for i in range(1, nb):
        if g[i] > g[i - 1]:
            g[i] = k * g[i - 1] + (1 - k) * g[i]
    gs = np.interp(np.arange(n), np.arange(nb) * b + b / 2, g)
    return np.clip(x * gs[:, None], -db(techo_db), db(techo_db))


def guardar(ruta, x, bits="PCM_24"):
    import soundfile as sf
    Path(ruta).parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(ruta), x, SR, subtype=bits)


def medir_lufs(ruta):
    """LUFS integrado, rango y pico real (ffmpeg ebur128)."""
    r = subprocess.run([FFMPEG, "-hide_banner", "-nostats", "-i", str(ruta), "-vn",
                        "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", check=True)
    fin = r.stderr[r.stderr.rindex("Summary:"):]
    sacar = lambda patron: float(re.search(patron, fin).group(1))
    return sacar(r"[I]:\s+(-?[\d.]+) LUFS"), sacar(r"LRA:\s+(-?[\d.]+) LU"), sacar(r"Peak:\s+(-?[\d.]+) dBFS")


def lufs_de(x):
    import soundfile as sf
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "m.wav"
        sf.write(str(p), x, SR, subtype="FLOAT")
        return medir_lufs(p)[0]


def masterizar(x, objetivo=-16.0, techo=-2.0, fundido=0.25):
    x = filtro(x, alto=32, orden=3)
    n = int(fundido * SR)
    x[-n:] *= (np.cos(np.linspace(0, np.pi / 2, n)) ** 2)[:, None]
    x[:96] *= np.linspace(0, 1, 96)[:, None]
    x /= max(np.abs(x).max(), 1e-9)
    g = db(objetivo - lufs_de(x * 0.5)) * 0.5
    for _ in range(4):
        y = limitar(x * g, techo)
        error = objetivo - lufs_de(y)
        if abs(error) < 0.15:
            break
        g *= db(error)
    return y
