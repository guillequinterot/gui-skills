"""Entorno de Python de los scripts que necesitan numpy.

En un PC puede que `python` (el del sistema) no tenga numpy y que sí lo tenga el entorno de la voz local
(~/.gui-skills/kokoro/venv, o $VEA_KOKORO_DIR). En vez de morir con ModuleNotFoundError, el script se vuelve a lanzar con ese Python.
No instala nada. Si no hay entorno con qué relanzar, el `import numpy` falla como siempre.
"""
import importlib.util
import os
import subprocess
import sys


def python_del_entorno():
    venv = os.path.join(os.environ.get("VEA_KOKORO_DIR") or os.path.join(os.path.expanduser("~"), ".gui-skills", "kokoro"), "venv")
    return next((p for p in (os.path.join(venv, "Scripts", "python.exe"), os.path.join(venv, "bin", "python")) if os.path.exists(p)), None)


def asegurar_numpy(nombre, tiene=None, lanzar=subprocess.call):
    """Llamar con __name__ antes de `import numpy`. Solo actúa al ejecutar el script (no al importarlo) y una sola vez."""
    if tiene is None:
        tiene = importlib.util.find_spec("numpy") is not None
    if nombre != "__main__" or tiene or os.environ.get("VEA_REEJECUTADO"):
        return
    py = python_del_entorno()
    if py:
        sys.exit(lanzar([py, os.path.abspath(sys.argv[0])] + sys.argv[1:], env=dict(os.environ, VEA_REEJECUTADO="1")))
