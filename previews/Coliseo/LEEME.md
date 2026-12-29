# Coliseo de duelos

Diseño hecho en Blender. No se subió nada a Roblox ni se probó en Studio.

- `Coliseo.blend`: el coliseo completo, con sus texturas dentro. El campo y los árboles de alrededor son solo para las imágenes, igual que las personas que se ven en ellas.
- `1_Exterior.jpg`, `2_Arena.jpg`, `3_Gradas.jpg`, `4_Interior.jpg`, `5_Noche.jpg`: las vistas. `6_Plano_de_la_arena.jpg`: la arena desde arriba.

Se genera con `tools/coliseum` (`build.py` lo arma, `shots.py` saca imágenes, `check.py` lo revisa). Usa piezas de `tools/airbase`.
Va en el lugar `Coliseum` del mapa. Mide 440 studs de lado a lado, 492 con la plaza, y entra en el terreno llano que el plan le reserva.

## Cómo quedó después del desastre

- Fachada con más tramos caídos, piedra quemada, hiedra, arcos tapiados con tablas y un lado entero derrumbado y ennegrecido.
- Gradas con derrumbes, asientos rotos o reemplazados por tablas, techos sin tejas y vidrios partidos o cambiados por barrotes y chapas.
- Galerías con escombros y parte de los faroles apagados.
- Plaza con autos abandonados, barricadas, tambores encendidos, refugios y árboles secos. Los tres accesos siguen libres.
- Lo roto es solo a la vista: la barrera que separa al público de la arena sigue entera.

## La arena

- 220 studs de diámetro, con una entrada al oeste (equipo rojo) y otra al este (equipo turquesa), cada una con su sala y cuatro puestos de equipo.
- 35 obstáculos. La mitad de un equipo es igual a la del otro, girada. Ninguna línea de tiro va de una puerta a la otra.
- Entre ellos, dos autobuses quemados en los que se puede entrar, dos autos quemados y el obelisco partido del centro.
- De puerta a puerta hay 223 studs: los equipos se cruzan a los 7 segundos andando o a los 4,6 corriendo.
- Para mover, quitar o agregar obstáculos se cambia la lista `LAYOUT` de `arena.py`; cada uno se pone dos veces, uno por equipo. Después hay que pasar `check.py`.

## El público

- Unos 5.000 lugares en dos gradas, dos palcos de honor, galerías, escaleras y mesas de inscripción con 1v1, 2v2, 3v3 y 4v4.
- Un vidrio separa las gradas de la arena. Encima sigue una barrera invisible hasta los 60 studs de alto, para que nadie salte adentro.
- El público no puede llegar a la arena ni a las salas de los equipos mientras sus puertas estén cerradas.

## Lo que falta hacer en el juego

Es código, sin hacer: inscribirse, abrir rejas y puertas, contar el tiempo y los puntos, y dar los Honor Coins.
Quedan puestas las marcas donde va cada cosa: `DuelGate`, `DuelDoor`, `DuelSpawn`, `DuelLocker`, `DuelDesk`, `HonorSeat`, `ScoreScreen`, `TimeScreen` y `Floodlight`.
