# Carreteras, autopistas, caminos y metro

Diseño hecho en Blender. No se subió nada a Roblox ni se probó en Studio.

- `Carreteras.blend`: toda la red sobre el relieve del mapa, con sus texturas dentro. El terreno (`Terreno de muestra`) es solo para las imágenes.
- `1_Autopistas.jpg` a `7_Metro_historia.jpg`: las vistas. `8_Encaje_con_la_ciudad.jpg`: los encuentros con el modelo de la ciudad ampliada al lado. `9_Encaje_con_Las_Vegas.jpg`: lo mismo con Las Vegas. Ninguna de las dos ciudades está dentro de `Carreteras.blend`.
- `trazado.png`: el plano de la red. `trazado.json`: lo mismo en números (empalmes, alturas, solares), para los demás lugares.
- `montaje.json` y `relieve.npz`: lo que hace falta para montarlo: el suelo ya nivelado, los puentes y lo que hay que vaciar del terreno (túnel, metro, estación y salidas).
- `choques.json`: las cajas que frenan a quien camina o conduce.

## Qué hay

- Dos autopistas de cuatro carriles (82 studs de ancho), carreteras de dos carriles (32) y caminos de tierra (19), con dos rotondas y ramales de enlace. Unen todos los lugares del mapa, las dos ciudades, las fábricas y los tres pueblos.
- Once puentes y viaductos y el túnel de la meseta. Altura libre: 26 studs en los puentes sobre carreteras y en el túnel, unos 24 bajo las vigas del cruce del este.
- El metro de la ciudad a Las Vegas: 7.700 studs, con trenes en los que se puede entrar, la estación abandonada Copper Creek, un tramo inundado, dos derrumbes, el corte de la milicia, un tramo sin terminar en la roca y cuatro escaleras a la superficie.
- Ocho paradas con interior: dos gasolineras, motel, área de descanso, restaurante, parada de camiones, control de la milicia y depósito de quitanieves.
- La historia: la evacuación atascada al salir de la ciudad y los convoyes de la milicia que iban a la central.

## Encaje con la ciudad ampliada (31 de diciembre de 2026)

- Este: Meridian Avenue sale en (-1998, -156) y sube a la rotonda en 72 studs, con una pendiente del 12 %.
- Norte: la carretera empieza en (-3028, -1077). Sur: en (-2902, 1014); la parada de camiones bajó 8 studs y se apartó 8 para seguirla.
- Puente Sur: empieza en (-3688, 576), al final de Willow Street, y sube al 13,6 %. El puente bajó unos 2 studs y sus vigas son más finas.
- La autopista baja dentro de la ciudad sobre un puente más largo (395 studs) y luego entre dos muros. No pasa de 50 studs a cada lado de su eje.
- Salida del metro en la plaza de (-2180, 909). Al montarla hay que abrir el suelo de la plaza bajo la caseta: `montaje.json`, `exits`, el primero.

## Encaje con Las Vegas ampliada (31 de diciembre de 2026)

- El suelo de `relieve.npz` ya es plano a 148 de x = 4080 a 5540 y de z = 3060 a 4034, con el valle del sur y del este rellenado. No están abiertas las piscinas ni las bocas del metro de Las Vegas: son la lista `PITS` de `tools/vegas/plan.py`.
- La autopista (4080, 3360) y la Carretera del Hielo (4750, 3060) entran en los mismos puntos, ahora rectas con sus calles. Para eso la autopista se movió hasta 38 studs en sus últimos 560.
- El metro no cambió: entrega la vía en (4200, 3360), con el riel a 102. Queda con 44 studs de terreno sobre el riel como mínimo en ese tramo.

### El oeste, el puente colgante y el aeródromo (1 de enero de 2027)

- Las carreteras, la autopista y el metro no cambiaron. Solo cambió el suelo de `relieve.npz`, entre x = 2400 y 4160 y z = 2740 y 4092.
- **Oeste**: plano a 148 de x = 3260 a 4096 y de z = 3452 a 4028. Al norte, y al oeste hasta z = 3770, lo sostiene el muro del modelo de Las Vegas. Ahí el suelo de fuera queda como estaba y el plano empieza 8 studs detrás del muro, para que no salga tierra por delante; encima está la calle. Por el resto baja en talud de 70 studs.
- **Aeródromo**: planas a 148 sus tres franjas. Donde llega el puente se cortan hasta 29 studs de loma. La esquina noroeste de los hangares da al borde de la meseta, y ahí se rellenan hasta 65.
- **Puente**: el cañón no se rellena. Solo cambia el suelo de sus últimos 30 studs, al llegar al aeródromo.
- Distancias desde el borde de la autopista: 24 studs al muro del oeste, 79 a la pista y 118 al puente. El metro pasa por fuera del muro, unos 46 studs desde su eje.
- Las lagunas y piscinas del oeste no están abiertas en el suelo: son la lista `SUNK` de `tools/vegas/plan.py`.

## Texturas sin varillas

El hormigón con varillas oxidadas (`ConcretoArmado` 1 y 2, `ConcretoReforzado` 2 y 3) se cambió por hormigón agrietado, porque de lejos las varillas parecían letras o cruces. `LadrilloPintado` pasó al nivel 0, porque su ladrillo rojo parecía salpicaduras; hoy no se usa en las carreteras. La lista está en `NO_BARS`, al final de `tools/roads/base.py`. Para volver a las de antes se genera todo con `BARS=1`.

## Cómo se genera

`tools/roads`, siempre con `sh tools/roads/run.sh <archivo>`:

1. `plan.py` dice qué une cada carretera; `route.py` calcula el trazado sobre el relieve.
2. `build.py` lo arma (`ways` calzada, `spans` puentes, `sides` vallas y señales, `stops` paradas, `traffic` vehículos, `metro` y `trains`).
3. `check.py` mide triángulos, que pase un vehículo de 12 studs de ancho y 22 de alto por toda la red, que se pueda recorrer el metro a pie y que el suelo no tape el asfalto.
4. `shots.py` saca las imágenes y guarda el .blend; `beside_city.py` saca vistas junto al modelo de la ciudad, o al de Las Vegas con `PLACE=vegas`; `mount.py` escribe los datos de montaje.

Si se mueve un lugar, se cambia solo en `plan.py` y se repite todo.
