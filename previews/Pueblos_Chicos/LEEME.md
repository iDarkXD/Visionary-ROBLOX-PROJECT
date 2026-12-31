# Pueblos chiquitos y casas sueltas

Diseño hecho en Blender. No se subió nada a Roblox ni se probó en Studio.

- `Pine_Hollow.blend`, `Millbrook.blend`, `Copper_Palms.blend`: los tres pueblos, con sus texturas dentro. El suelo y los cerros de alrededor son solo para las imágenes.
- `Casas_Sueltas.blend`: las 14 casas en filas, separadas 130 studs. Ahí no están en su sitio del mapa.
- `1_` a `10_`: las imágenes. Los planos llevan el nombre de cada edificio.
- `sitios.json`: dónde va cada pueblo, cada edificio y cada casa en el mapa, con su altura y su giro.

Se genera con `tools/hamlets`: `towns.py` arma los pueblos, `loners.py` las casas sueltas, `shots.py` saca imágenes, `check.py` revisa y `sites.py` escribe los sitios. Usa piezas de `tools/airbase` y `tools/reactor`. Los nombres de los pueblos los inventé yo y se cambian en `towns.py`.

## Los pueblos

Cada uno mide 420 x 320 studs, con una calle ancha en medio. Se puede entrar en todos los edificios.

| Pueblo | Zona | Qué tiene |
| --- | --- | --- |
| Pine Hollow | Nieve | Tienda, taberna, capilla, guardabosques, clínica, taller con gasolinera, aserradero, tres casas (una con daños de incendio) y cinco cabañas |
| Millbrook | Granja | Cafetería, tienda de granos, comisaría con celdas, escuela, capilla, gasolinera, granja con granero y silos, maizal y cuatro casas |
| Copper Palms | Mina, selva | Cantina, tienda de la mina, oficina de minerales, barracas, taller, capilla, mercado, vías con vagonetas, cinco casas y cinco chozas |

En los tres hay autos abandonados y quemados, barricadas, basura, campamentos y techos rotos. En Millbrook y Copper Palms queda además una casa quemada hasta los cimientos.

## Las casas sueltas

Cada lote mide 90 x 90 y su frente mira a la carretera.

| Casa | Qué es |
| --- | --- |
| 1 | Casa quemada, con la chimenea en pie y un cobertizo |
| 2 | Cabaña de troncos con leña y un campamento |
| 3 | Casa de piedra |
| 4 | Cabaña con torre de vigilancia de incendios |
| 5 | Granja de dos pisos con tractor y molino |
| 6 | Casa de lámina entre palmeras |
| 7 | Rancho con corral y tanque de agua |
| 8 | Casa rodante |
| 9 | Casa con cerca blanca |
| 10 | Casa de adobe en el desierto |
| 11 | Casa fortificada con sacos de arena y puesto de vigía. Desde el 2026-12-31 está dentro de la ciudad ampliada, en el barrio Willow Park |
| 12 | Casa sobre pilotes en el pantano, con pasarela y muelle |
| 13 | Casa con generador y antena |
| 14 | Cabaña en la nieve |

## La Casa 11 en la ciudad

La ciudad principal creció el 2026-12-31 y le dejó un lote vacío de 90 x 90 en (-3417, 647). La casa se apoya en el jardín del barrio, a -5,15 (la calle está a -5,75). Ahora tiene camino de concreto, entrada para el auto y buzón, y comparte las cercas de los vecinos. Las otras 13 casas quedan fuera de la ciudad; la más cercana es la Casa 5, a 35 studs del borde. `tools/hamlets/incity.py` la muestra puesta en su lote.

## Revisión

- 177 cuartos en los pueblos y 67 en las casas sueltas: se llega caminando a todos.
- 335 muebles con botín en los pueblos y 124 en las casas: se alcanzan todos.
- Triángulos: Pine Hollow 528.000, Millbrook 614.000, Copper Palms 532.000, las 14 casas juntas 585.000. La malla más grande tiene 15.000 (el límite es 20.000).
- Los recorridos se comprobaron con un programa propio, no jugando.

## Texturas

El 2026-12-31 se revisaron para no arriesgar la cuenta de Roblox. Aquí nunca se usó el hormigón con varillas oxidadas ni el ladrillo pintado. Sí se cambiaron el ladrillo encalado de los talleres y la comisaría, y el estuco roto de la Casa 10, porque su ladrillo rojo parecía manchas de lejos. La lista es `CALM`, en `tools/hamlets/base.py`; con `BARS=1` se genera todo con las texturas de antes.

## Para cuando se monte

- **Hay que aplanar el terreno** bajo cada pueblo y cada lote a la altura que dice `sitios.json`. Hoy está muy desigual en algunos: el lote de la Casa 2 va de -10 a 1 y el de la Casa 14 de 32 a 47.
- Las alturas y los lotes salen de `previews/Carreteras/trazado.json`. Si cambia el trazado, se vuelve a correr `sites.py`. La altura de la Casa 11 sale de la ciudad y está escrita en ese archivo.
- Los modelos llevan marcas para el juego: `Door` en las puertas, `Container` en los muebles con botín y `Ladder` en las escaleras de mano.
- Las puertas están entreabiertas o cerradas como decorado. Que se abran es trabajo del juego.
