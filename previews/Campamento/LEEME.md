# Campamento de los Visionarios

Diseño hecho en Blender. No se subió nada a Roblox ni se probó en Studio.

- `Campamento_Visionarios.blend`: el campamento completo, con sus texturas dentro. El bosque y el suelo son solo para las imágenes.
- `1_Exterior.jpg`, `2_Tiendas.jpg`, `3_Alrededores.jpg`, `4_Alarmas.jpg`, `5_Mesa_Estrategica.jpg`: las vistas.

Se genera con `tools/camp` (`make.py` lo arma, `shots.py` saca imágenes, `check.py` lo revisa). Usa piezas de `tools/airbase` y `tools/reactor`.
Está hecho a la medida del lugar `Camp` del mapa: 340 x 320 studs, con entradas al oeste y al sur.

Tercera versión: comedor grande, sala del líder con cuarto propio, tienda de prisioneros, y los zombies capturados fuera de la muralla, en 12 jaulas que sirven de alarma.
Los zombies de las imágenes son los de `Criaturas_Visionary`, todavía por aprobar. En el .blend las jaulas están vacías, con marcas donde el juego los pondría.
Cada jaula es una zona aparte (`Campamento alarma 01` a `12`): al montarla hay que apoyarla en la altura real del terreno. Que el zombie detecte al jugador y dé la alarma es código del juego, sin hacer.
Con 60 studs de alcance, nadie llega a la muralla sin pasar cerca de una jaula (`layout.unseen()` lo mide). Si se mueve una o cambia el alcance, hay que volver a medir.

La sala del líder tiene una mesa estratégica (`war.py`). Su mapa (`warmap.py`) sale de `tools/map/MapPlan.lua`: lugares, tierras, ríos y pasos están donde los pone el plan; la forma exacta de las montañas es aproximada.
