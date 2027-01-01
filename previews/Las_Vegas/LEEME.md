# Lost Vegas

Diseño hecho en Blender. No se subió nada a Roblox ni se probó en Studio.

- `Las_Vegas.blend`: la ciudad completa, con sus texturas dentro. La arena de alrededor es solo para las imágenes.
- `1_Ciudad.jpg` a `18_Puente_y_aerodromo.jpg`: las vistas.

Se genera con `tools/vegas`: `plan.py` tiene las medidas, `build.py` arma todo, `shots.py` y `final.sh` sacan las imágenes y `check.py` y `whole.py` la revisan.

## Dónde va

En la meseta del sureste, en el lugar que hoy ocupa el Outpost. Ocupa 1.460 por 974 studs a 148 de altura: de x = 4080 a 5540 y de z = 3060 a 4034 del mapa. El punto cero del diseño es x = 4600, z = 3360.

- Autopista por el oeste (4080, 3360) y carretera por el norte (4750, 3060).
- **Zona oeste**: de x = -1340 a -668 y de y = -504 a -92 del diseño. Ese terreno hoy es un valle: hay que rellenarlo hasta 148, sostenido por el muro que ya está en el modelo.
- **Puente**: sale de la esquina noroeste del oeste (-1334, -112) y cruza el cañón con 332 studs de largo. El cañón no se rellena.
- **Aeródromo**: en la otra meseta, con centro en (-1860, 340) y girado 26 grados. Hay que aplanar las tres franjas de la lista `FIELD_GROUND` de `plan.py` y cortar la loma donde termina el puente.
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
- **Oeste**: **Mirage Galleria** (centro comercial de dos plantas con cine), **Cactus Court** (cuatro bloques de departamentos), **Skyline Drive-In** (autocinema), **Port Mirage** (hotel con laguna, barco y faro), **Splash Canyon** (parque acuático) y **Silver Mesa Studios** (estudio de cine con tres foros).
- **Puente del cañón**: colgante, de dos carriles. Entre los autos abandonados queda un paso de 10 studs de ancho de punta a punta. Se sube a las dos torres.
- **Mesa Field**: aeródromo con pista, dos hangares, terminal, torre de control, dos helipuertos y un avión de carga partido en el que se puede entrar.
- El norte queda libre como reserva.

No hay casinos ni apuestas de ningún tipo: son hoteles, teatros y salones recreativos con el mismo neón. Tampoco hay alcohol. Los nombres y los letreros son inventados.

## Cómo se recorre

- Se entra en todos los edificios.
- En las tres torres hay pisos bloqueados, pero siempre se llega a la cima. En el Brass Crown y el Moonlit Reef además hay tramos de escalera caídos, así que hay que cruzar de una escalera a otra por los pisos abiertos.
- A la noria, la torre de caída, la torre de agua y el techo de la calle de luces se sube por escaleras de mano. A la cima de la montaña rusa se llega caminando desde su estación.
- Los vehículos caben en la avenida (62 studs de ancho) y en las calles (32).

## Falta hacer en el juego

Al subirla habrá que cargarla por zonas, porque es grande: 7.336 mallas distintas, 4,3 millones de triángulos y unas 51.800 cajas de choque. Ninguna malla pasa de 15.000 triángulos. El botín, las puertas y las máquinas están puestos como marcas y piezas. Su código no está hecho.
