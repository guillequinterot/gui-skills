# Ejemplo de keyword research: datos INVENTADOS

Todo lo de esta carpeta es ficticio (tema, keywords, volúmenes, autoridades y dominios `.example`). Sirve para
probar los scripts `kwr_*.py` de punta a punta. **No es evidencia de demanda ni de ninguna SERP real.**

Desde la carpeta de la skill, escribiendo las salidas fuera del repo (`<salida>`):

```bash
E=assets/examples/kwr
python scripts/kwr_expandir.py --archivo-semillas $E/semillas.txt --salida <salida>/consultas.csv
python scripts/kwr_limpiar.py $E/crudo.csv --negativas $E/negativas.txt --marcas $E/marcas.txt \
    --descartes $E/descartes.csv --proveedor ejemplo-planner \
    --salida <salida>/limpio.csv --descartadas <salida>/descartadas.csv
python scripts/kwr_serp_agrupar.py $E/keyword-serp.csv --volumenes <salida>/limpio.csv \
    --grupos <salida>/grupos.csv --pares <salida>/pares.csv
python scripts/kwr_veredicto.py $E/keyword-serp.csv --config $E/proyecto.json \
    --keywords <salida>/limpio.csv --grupos <salida>/grupos.csv --salida <salida>/keyword-veredicto.csv
```

Resultado esperado: «huerta en casa» es pilar y se une con dos variantes; la hidropónica queda para decidir a mano;
las de compra y de marca se saltan; la compostera queda `sin_serp`. La limpieza marca «huerta en casa» en la columna
`conflicto` (llega repetida con 480 y 470) para que una persona elija la cifra.
