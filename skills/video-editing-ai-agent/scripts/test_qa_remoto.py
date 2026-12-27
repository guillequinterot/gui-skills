import sys, tempfile, os, unittest
sys.path.insert(0, 'scripts')
import voz, remoto_equipo as eq, remoto
from unittest.mock import patch
class QA(unittest.TestCase):
 def test_comparar(self):
  w=lambda s:[{'w': x} for x in s.split()]
  self.assertEqual(voz.comparar_guion('hola mundo',w('hola mundo')),([],[]))
  self.assertEqual(voz.comparar_guion('hola mundo',w('hola mundo frase inventada'))[1],['frase','inventada'])
  self.assertEqual(voz.comparar_guion('hola mundo',[])[0],['hola','mundo'])
  self.assertEqual(voz.comparar_guion('{20|veinte} controles',w('veinte controles')),([],[]))
 def test_enlace_salida(self):
  with tempfile.TemporaryDirectory() as d:
   os.mkdir(os.path.join(d,'salida'))
   target=os.path.join(d,'otro');os.mkdir(target)
   if os.name == 'nt':
    import _winapi
    _winapi.CreateJunction(target,os.path.join(d,'salida','enlace'))
   else: os.symlink(target,os.path.join(d,'salida','enlace'))
   with self.assertRaises(eq.Rechazo): eq.resultados(d)
   os.rmdir(os.path.join(d,'salida','enlace')) if os.name=='nt' else os.unlink(os.path.join(d,'salida','enlace'))
 def test_salida_vacia_no_se_marca(self):
  class Transporte:
   def __init__(self, cfg): self.ops = []
   def agente(self, orden, *args):
    self.ops.append(orden["op"])
    return {"estado":"terminado", "ruta":"x", "archivos":[]}
  fake = Transporte({})
  with patch.object(remoto, "Transporte", return_value=fake):
   self.assertEqual(remoto.recibir({"trabajos":"x", "recibidos":"x"}, "2026-01-01-x", None), 1)
  self.assertEqual(fake.ops, ["archivos"])
unittest.main()
