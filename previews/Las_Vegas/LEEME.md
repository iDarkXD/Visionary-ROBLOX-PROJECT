# Lost Vegas

Diseño hecho en Blender. No se subió nada a Roblox ni se probó en Studio.

- `Las_Vegas.blend`: la ciudad completa, con sus texturas dentro. La arena de alrededor es solo para las imágenes.
- `1_Ciudad.jpg` a `13_Barrio.jpg`: las vistas.

Se genera con `tools/vegas`: `plan.py` tiene las medidas, `build.py` arma todo, `shots.py` y `final.sh` sacan las imágenes y `check.py` y `whole.py` la revisan.

## Dónde va

En la meseta del sureste, en el lugar que hoy ocupa el Outpost. Ocupa 1.460 por 974 studs a 148 de altura: de x = 4080 a 5540 y de z = 3060 a 4034 del mapa. El punto cero del diseño es x = 4600, z = 3360.

- Autopista por el oeste (4080, 3360) y carretera por el norte (4750, 3060).
- Metro por el oeste (4200, 3360), con el riel a 102 de altura.
- El terreno tiene que quedar plano a 148 y abierto en las tres piscinas, en las cuatro bocas del metro y en la estación (lista `PITS` de `plan.py`).

## Qué tiene

- **Brass Crown**: hotel de 10 pisos, con salón de baile, restaurante, cocina y un refugio bajo la cúpula.
- **Moonlit Reef**: hotel de 11 pisos con un lado caído, acuario, dos piscinas y toboganes.
- **The Comet**: torre redonda con un platillo en la cima, salón recreativo y sala de estrellas.
- **Starfall Theatre**: sala con balcón, escenario, pasarela y camerinos.
- **King Coyote**, **Rolling Thunder** (bolera), **tiendas**, **Dusty Comet Motel**, cafetería, gasolinera, taller y cementerio de letreros, estacionamiento de tres pisos, noria y estación de metro.

### Ampliación

- **Este**: **The Milky Way** (calle techada de luces), **Palm Meridian** (hotel de 9 pisos), **The Emerald Keep** (hotel castillo), **Supernova Arena** (estadio de espectáculos), **The Little Star** (salón de bodas) y **Encore Station** (autobuses).
- **Sureste**: **Sundown Speedway** (circuito con tribunas, talleres y torre de control), **Nova Motors** (venta de autos) y **Big Torque Garage**.
- **Sur**: **Dusty's Fun Fair**, con la montaña rusa **The Rattler**, carrusel, autos de choque, torre de caída, sillas voladoras, carpa, puestos y la casa del miedo **Blackwood Manor**.
- **Suroeste**: **Mesquite Lane** (siete casas), **Mesquite School**, **Mesquite Clinic**, **Prairie Mart**, lavandería, ferretería, parque y torre de agua.
- El norte queda libre como reserva.

No hay casinos ni apuestas de ningún tipo: son hoteles, teatros y salones recreativos con el mismo neón. Tampoco hay alcohol. Los nombres y los letreros son inventados.

## Cómo se recorre

- Se entra en todos los edificios.
- En las tres torres hay pisos bloqueados, pero siempre se llega a la cima. En el Brass Crown y el Moonlit Reef además hay tramos de escalera caídos, así que hay que cruzar de una escalera a otra por los pisos abiertos.
- A la noria, la torre de caída, la torre de agua y el techo de la calle de luces se sube por escaleras de mano. A la cima de la montaña rusa se llega caminando desde su estación.
- Los vehículos caben en la avenida (62 studs de ancho) y en las calles (32).

## Falta hacer en el juego

Al subirla habrá que cargarla por zonas, porque es grande. El botín, las puertas y las máquinas están puestos como marcas y piezas. Su código no está hecho.
