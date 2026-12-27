#!/usr/bin/env python3
"""Pruebas de puerta_huella.py. Datos inventados; sin red."""
from __future__ import annotations

import contextlib
import hashlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import puerta_huella as ph  # noqa: E402

CABECERA = (Path(__file__).resolve().parent.parent / "templates" / "registro-puerta.csv").read_text(encoding="utf-8-sig").strip()


class PuertaHuellaTest(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.caption = self._archivo("caption.txt", b"Dos precios para la misma cocina.\n")
        self.video = self._archivo("reel.mp4", b"video-1")
        self.subs = self._archivo("reel.srt", b"1\n00:00:00,000 --> 00:00:01,000\nHola\n")
        self.piezas = [self.caption, self.video, self.subs]
        self.registro = self.dir / "registro-puerta.csv"

    def _archivo(self, nombre: str, datos: bytes) -> Path:
        ruta = self.dir / nombre
        ruta.write_bytes(datos)
        return ruta

    def _registrar(self, *filas: dict) -> None:
        columnas = CABECERA.split(",")
        lineas = [CABECERA] + [",".join(f.get(c, "") for c in columnas) for f in filas]
        self.registro.write_text("\n".join(lineas) + "\n", encoding="utf-8")

    def _fila(self, **cambios: str) -> dict:
        base = {"pieza": "reel-1", "pasada": "final", "huella": ph.huella(self.piezas), "decision": "publicar",
                "reviso_persona": "dueno 2026-12-26"}
        return {**base, **cambios}

    def _cotejar(self, archivos: list[Path], *extra: str) -> tuple[int, str]:
        salida = io.StringIO()
        with contextlib.redirect_stdout(salida):
            codigo = ph.main(["--registro", str(self.registro), "--pieza", "reel-1", *extra, *map(str, archivos)])
        return codigo, salida.getvalue()

    def test_un_archivo_da_su_sha256_recortado(self) -> None:
        self.assertEqual(ph.huella([self.caption]), hashlib.sha256(self.caption.read_bytes()).hexdigest()[:12])

    def test_pieza_intacta_pasa(self) -> None:
        self._registrar(self._fila())
        self.assertEqual(self._cotejar(self.piezas, "--programar")[0], 0)

    def test_cambiar_el_video_con_el_mismo_caption_no_pasa(self) -> None:
        self._registrar(self._fila())
        self.video.write_bytes(b"video-2")
        codigo, salida = self._cotejar(self.piezas)
        self.assertEqual(codigo, 1)
        self.assertIn("huella", salida)

    def test_cambiar_los_subtitulos_no_pasa(self) -> None:
        self._registrar(self._fila())
        self.subs.write_bytes(b"otro")
        self.assertEqual(self._cotejar(self.piezas)[0], 1)

    def test_quitar_anadir_o_reordenar_un_medio_no_pasa(self) -> None:
        self._registrar(self._fila())
        extra = self._archivo("lamina.jpg", b"img")
        for archivos in (self.piezas[:2], self.piezas + [extra], [self.caption, self.subs, self.video]):
            self.assertEqual(self._cotejar(archivos)[0], 1, archivos)

    def test_solo_la_huella_del_caption_no_vale_para_la_pieza(self) -> None:
        self._registrar(self._fila(huella=ph.huella([self.caption])))
        self.assertEqual(self._cotejar(self.piezas)[0], 1)

    def test_programar_exige_persona_y_pasada_final(self) -> None:
        self._registrar(self._fila(reviso_persona=""))
        self.assertEqual(self._cotejar(self.piezas)[0], 0)  # borrador para revisar
        self.assertEqual(self._cotejar(self.piezas, "--programar")[0], 1)
        self._registrar(self._fila(pasada="texto"))
        self.assertEqual(self._cotejar(self.piezas)[0], 1)  # no hay pasada final
        self.assertEqual(self._cotejar(self.piezas, "--pasada", "texto", "--programar")[0], 1)

    def test_manda_la_ultima_fila(self) -> None:
        self._registrar(self._fila(), self._fila(decision="reescribir"))
        self.assertEqual(self._cotejar(self.piezas)[0], 1)
        self._registrar(self._fila(), self._fila(pasada="texto", decision="descartar"))
        self.assertEqual(self._cotejar(self.piezas)[0], 1)

    def test_pendiente_no_pasa(self) -> None:
        self._registrar(self._fila(decision="pendiente", semaforo="amarillo"))
        codigo, salida = self._cotejar(self.piezas)
        self.assertEqual(codigo, 1)
        self.assertIn("pendiente", salida)

    def test_archivo_ausente_o_registro_sin_columnas(self) -> None:
        self._registrar(self._fila())
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(self._cotejar([self.dir / "no-existe.mp4"])[0], 2)
            self.registro.write_text("pieza,huella\nreel-1,abc\n", encoding="utf-8")
            self.assertEqual(self._cotejar(self.piezas)[0], 2)


if __name__ == "__main__":
    unittest.main()
