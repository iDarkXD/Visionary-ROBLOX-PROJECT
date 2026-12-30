# Ciudad principal

Diseño hecho en Blender. No se subió nada a Roblox ni se probó en Studio.

- `Ciudad_Principal.blend`: la ciudad entera, con sus texturas dentro a 512 píxeles. Pide bastante memoria para abrirse. No está en GitHub porque pasa de 100 MB.
- `Ciudad_completa`: vistas de todo junto. `Tanda_1` a `Tanda_6`: vistas por partes.

Se genera con `tools/city`: `build.py` la arma, `shots.py` saca imágenes y `check.py` la revisa. Usa piezas de `tools/airbase` y `tools/reactor`.

## Qué tiene

- **1320 x 1040 studs**, sin muro. Una avenida principal y siete calles, con espacio para manejar.
- **Policía** con armería y equipaje, **bomberos** con garaje y tubo, y **banco** con bóveda en el sótano.
- **19 edificios de pisos** con lavanderías y tiendas de conveniencia abajo, **5 de oficinas** y una fila de casas.
- **Cinco rascacielos**: Meridian (44 pisos), hotel Aurora (32), Pacífico (28), Orion (24) y una obra sin terminar (18). Tienen pisos cerrados, pero siempre hay una escalera hasta arriba: a mitad de camino toca cruzar un piso para seguir por la otra.
- **Supermercado**, **teatro** con balcón y camerinos, y **cine** de dos salas.
- **Hospital** con helipuerto y carpas, **clínica**, **laboratorios** con tanques, **escuela** con gimnasio y patio, y **ayuntamiento** con reloj.
- **Gasolinera** con tienda y taller, y **estacionamiento** de varios niveles.
- **Metro** con tres estaciones: Palm Drive, Union Plaza y Eastgate, que está inundada. Un boquete en Union Plaza da a la bóveda del banco. El túnel del sureste sigue hacia Las Vegas.
- **Autopista elevada** al norte, con autos varados y un tramo caído sobre la calle.
- Plaza, parques, estacionamientos, callejones y campamentos.

## Revisión

- Se llega caminando a todos los cuartos de todos los edificios, a las cajas de botín y a la cima de los cuatro rascacielos terminados.
- Se llega a las tres estaciones y a la bóveda por el boquete. Un auto puede llegar a todos los cruces.
- La malla más grande tiene 11.192 triángulos (el límite es 20.000).
- Los recorridos se comprobaron con un programa propio, no jugando.

## Para cuando se monte

- Son 13.022 mallas distintas y 5,2 millones de triángulos sin contar repeticiones. Es mucho para subir de una vez: hay que juntar mallas y cargar la ciudad por zonas.
- Cada piso es una zona aparte, para que el juego cargue solo lo cercano.
- El suelo plano de MapPlan (1120 x 780) tiene que crecer a 1320 x 1040.
- El túnel a Las Vegas y la autopista siguen en `tools/roads`.
