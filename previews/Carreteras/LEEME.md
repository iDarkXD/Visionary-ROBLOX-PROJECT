# Carreteras, autopistas, caminos y metro

Diseño hecho en Blender. No se subió nada a Roblox ni se probó en Studio.

- `Carreteras.blend`: toda la red sobre el relieve del mapa, con sus texturas dentro. El terreno (`Terreno de muestra`) es solo para las imágenes.
- `1_Autopistas.jpg` a `7_Metro_historia.jpg`: las vistas.
- `trazado.png`: el plano de la red. `trazado.json`: lo mismo en números (empalmes, alturas, solares), para los demás lugares.
- `montaje.json` y `relieve.npz`: lo que hace falta para montarlo: el suelo ya nivelado, los puentes y lo que hay que vaciar del terreno (túnel, metro, estación y salidas).
- `choques.json`: las cajas que frenan a quien camina o conduce.

## Qué hay

- Dos autopistas de cuatro carriles (82 studs de ancho), carreteras de dos carriles (32) y caminos de tierra (19), con dos rotondas y ramales de enlace. Unen todos los lugares del mapa, las dos ciudades, las fábricas y los tres pueblos.
- Once puentes y viaductos y el túnel de la meseta. Altura libre: 26 studs en los puentes sobre carreteras y en el túnel, unos 24 bajo las vigas del cruce del este.
- El metro de la ciudad a Las Vegas: 7.700 studs, con trenes en los que se puede entrar, la estación abandonada Copper Creek, un tramo inundado, dos derrumbes, el corte de la milicia, un tramo sin terminar en la roca y cuatro escaleras a la superficie.
- Ocho paradas con interior: dos gasolineras, motel, área de descanso, restaurante, parada de camiones, control de la milicia y depósito de quitanieves.
- La historia: la evacuación atascada al salir de la ciudad y los convoyes de la milicia que iban a la central.

## Cómo se genera

`tools/roads`, siempre con `sh tools/roads/run.sh <archivo>`:

1. `plan.py` dice qué une cada carretera; `route.py` calcula el trazado sobre el relieve.
2. `build.py` lo arma (`ways` calzada, `spans` puentes, `sides` vallas y señales, `stops` paradas, `traffic` vehículos, `metro` y `trains`).
3. `check.py` mide triángulos, que pase un vehículo de 12 studs de ancho y 22 de alto por toda la red, que se pueda recorrer el metro a pie y que el suelo no tape el asfalto.
4. `shots.py` saca las imágenes y guarda el .blend; `mount.py` escribe los datos de montaje.

Si se mueve un lugar, se cambia solo en `plan.py` y se repite todo.
