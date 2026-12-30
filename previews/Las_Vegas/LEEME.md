# Lost Vegas

Diseño hecho en Blender. No se subió nada a Roblox ni se probó en Studio.

- `Las_Vegas.blend`: la ciudad completa, con sus texturas dentro. La arena de alrededor es solo para las imágenes.
- `1_Ciudad.jpg` a `9_Plano.jpg`: las vistas.

Se genera con `tools/vegas`: `plan.py` tiene las medidas, `build.py` arma todo, `shots.py` y `final.sh` sacan las imágenes y `check.py` la revisa.

## Dónde va

En la meseta del sureste, en el lugar que hoy ocupa el Outpost. Ocupa 1.040 por 600 studs a 148 de altura. El centro es x = 4600, z = 3360 del mapa.

- Autopista por el oeste (4080, 3360) y carretera por el norte (4750, 3060).
- Metro por el oeste (4200, 3360), con el riel a 102 de altura.
- El terreno tiene que quedar plano a 148 y abierto en las tres piscinas, en las cuatro bocas del metro y en la estación (lista `PITS` de `plan.py`).

## Qué tiene

- **Brass Crown**: hotel de 10 pisos, con salón de baile, restaurante, cocina y un refugio bajo la cúpula.
- **Moonlit Reef**: hotel de 11 pisos con un lado caído, acuario, dos piscinas y toboganes.
- **The Comet**: torre redonda con un platillo en la cima, salón recreativo y sala de estrellas.
- **Starfall Theatre**: sala con balcón, escenario, pasarela y camerinos.
- **King Coyote**, **Rolling Thunder** (bolera), **tiendas**, **Dusty Comet Motel**, cafetería, gasolinera, taller y cementerio de letreros, estacionamiento de tres pisos, noria y estación de metro.

No hay casinos ni apuestas de ningún tipo: son hoteles, teatros y salones recreativos con el mismo neón. Tampoco hay alcohol. Los nombres y los letreros son inventados.

## Cómo se recorre

- Se entra en todos los edificios.
- En las tres torres hay pisos bloqueados, pero siempre se llega a la cima. En el Brass Crown y el Moonlit Reef además hay tramos de escalera caídos, así que hay que cruzar de una escalera a otra por los pisos abiertos.
- A la noria se sube por la escalera de su mástil.
- Los vehículos caben en la avenida (62 studs de ancho) y en las calles (32).

## Falta hacer en el juego

El botín, las puertas y las máquinas están puestos como marcas y piezas. Su código no está hecho.
