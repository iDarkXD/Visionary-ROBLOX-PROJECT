# Ciudad principal

Diseño hecho en Blender. No se subió nada a Roblox ni se probó en Studio.

- `Ciudad_Principal.blend`: la ciudad entera, con sus texturas dentro a 512 píxeles. Pide bastante memoria para abrirse. No está en GitHub porque pasa de 100 MB.
- `Ampliacion`: la ciudad ampliada el 31 de diciembre de 2026, con un plano con nombres.
- `Ciudad_completa` y `Tanda_1` a `Tanda_6`: vistas de antes de ampliarla. Lo que muestran sigue igual.

Se genera con `tools/city`: `build.py` la arma, `shots.py` saca imágenes y `check.py` la revisa. Usa piezas de `tools/airbase` y `tools/reactor`.

## Qué tiene

- **1690 x 2090 studs** contando lo ampliado, sin muro. El centro mide 1320 x 1040.
- **Policía** con armería y equipaje, **bomberos** con garaje y tubo, y **banco** con bóveda en el sótano.
- **19 edificios de pisos** con lavanderías y tiendas de conveniencia abajo, **5 de oficinas** y una fila de casas.
- **Cinco rascacielos**: Meridian (44 pisos), hotel Aurora (32), Pacífico (28), Orion (24) y una obra sin terminar (18). Tienen pisos cerrados, pero siempre hay una escalera hasta arriba: a mitad de camino toca cruzar un piso para seguir por la otra.
- **Supermercado**, **teatro** con balcón y camerinos, y **cine** de dos salas.
- **Hospital** con helipuerto y carpas, **clínica**, **laboratorios** con tanques, **escuela** con gimnasio y patio, y **ayuntamiento** con reloj.
- **Gasolinera** con tienda y taller, y **estacionamiento** de varios niveles.
- **Metro** con tres estaciones: Palm Drive, Union Plaza y Eastgate, que está inundada. Un boquete en Union Plaza da a la bóveda del banco. El túnel del sureste sigue hacia Las Vegas.
- **Autopista elevada** al norte, con autos varados y un tramo caído sobre la calle.
- Plaza, parques, estacionamientos, callejones y campamentos.

## La ampliación

- **Sur, donde vivía la gente**
  - **Willow Park**: 36 casas de una planta con jardín y un parque con juegos y cancha. Una de ellas se quemó. Queda libre el lote de la casa suelta que ya estaba allí.
  - **Las Palmas**: urbanización cerrada con muro y garita, 15 casas de dos pisos, club, piscinas y cancha de tenis.
  - **Willowbrook**: cuatro edificios de apartamentos alrededor de su estacionamiento.
  - **Laurel Court**: 18 casas adosadas, juegos y un centro de cuatro locales.
  - **Sunnyside**: parque de caravanas, con la plaza de la salida del metro a Las Vegas: su suelo tiene el hueco de las escaleras, y la caseta y las escaleras están en la parte de carreteras.
- **Norte**: campo de béisbol, casas de Hillcrest, centro comercial de siete locales y autocine.
- **Este**: concesionario, hamburguesería, cinco locales, trasteros y más casas. La esquina del noreste queda libre porque por ahí baja la autopista de `tools/roads`.

## Revisión

- Se llega caminando a todos los cuartos de todos los edificios, a las cajas de botín y a la cima de los cuatro rascacielos terminados.
- Se llega a las tres estaciones y a la bóveda por el boquete. Un auto puede llegar a todos los cruces.
- La malla más grande tiene 14.585 triángulos (el límite es 20.000).
- Los recorridos se comprobaron con un programa propio, no jugando.

## Para cuando se monte

- Son 7.541 mallas distintas y 7,2 millones de triángulos sin contar repeticiones. Antes de ampliarla y aligerarla eran 13.022 mallas. Sigue siendo mucho para subir de una vez.
- Las piezas pequeñas comparten tres imágenes de colores (`Paleta_*.png`). Las casas repetidas comparten sus mallas.
- Cada piso es una zona aparte, para que el juego cargue solo lo cercano.
- El suelo plano de MapPlan (1120 x 780) tiene que crecer hasta cubrir la ciudad ampliada: x de -3688 a -1998 y z de -1077 a 1014, a la altura -5,75.
- La carretera del Puente Sur entra por Willow Street, en (-3688, 576). La salida del sur empieza en (-2902, 1014).
- El túnel a Las Vegas y la autopista siguen en `tools/roads`.
- El 2026-12-31 se cambiaron las texturas que Roblox podía tomar por otra cosa: el hormigón con varillas oxidadas (de lejos parecían letras o cruces) y el ladrillo blanco pintado (sus manchas rojas parecían salpicaduras). La lista está en `NO_BARS`, en `tools/city/base.py`. Con la variable `BARS=1` la ciudad se genera con las texturas de antes. Las fotos de `Ampliacion` ya tienen el cambio; las anteriores del centro, no.
