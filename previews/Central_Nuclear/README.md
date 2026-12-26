# Central nuclear y lago tóxico

La central completa con su canal y su lago, hecha en Blender con las texturas del proyecto. 1 unidad = 1 stud. El terreno de la central ocupa 1890 x 1430 studs, y el lago queda al sur.

Nada de esto está instalado en Roblox ni subido a ninguna cuenta.

## Archivos

- `mallas/*.fbx`: las 3.532 mallas, por zonas, en 119 archivos (62 MB). No llevan texturas dentro: las pone el módulo. Cada malla está una sola vez y ninguna pasa de 14.920 triángulos (Roblox admite 20.000).
- `mallas/imagenes/`: 9 imágenes de pantallas y mapas.
- `NuclearPlant.rbxmx`: el módulo que arma la central en Studio, con las posiciones, colisiones, luces, puertas, terreno y lugares.
- `Central_Nuclear_texturas.txt`: las 116 MaterialVariants que usa. 16 son nuevas; las otras ya las usa la base militar.
- `numeros.json`: cuánto pesa cada zona.

El modelo completo para Blender es `Central_Nuclear_etapa6.blend`, en `previews/Reactor` del PC. No está en git por su tamaño.

Todos los nombres empiezan por `NP_` o `NuclearPlant`, así que no chocan con los de la base (`AB_`, `AirBase`).

## Instalar en Studio

Hacerlo primero en una copia del lugar.

1. Instalar las MaterialVariants de `Central_Nuclear_texturas.txt` que falten. Si la base militar ya está instalada, solo las 16 de la primera lista. Las que no estén se ven con el material de Roblox más parecido y su color.
2. Importar los `.fbx` de `mallas/` con Import 3D (unidad: Studs, sin cambiar los ejes ni los nombres). Al importar se ven grises; es normal. Esto sube las mallas a la cuenta de Roblox.
3. Arrastrar `NuclearPlant.rbxmx` a ServerStorage.
4. Opcional: subir las imágenes de `mallas/imagenes` y escribir su id dentro del módulo, en `NuclearPlant.PICTURES`, por ejemplo `NuclearPlant.PICTURES.plant_map = "rbxassetid://123"`. Sin ellas las pantallas quedan lisas.
5. En la barra de comandos, ver si falta algo. No cambia nada:

```lua
require(game.ServerStorage.NuclearPlant).check()
```

6. Armar la central. Tarda, porque cambia el terreno por partes:

```lua
require(game.ServerStorage.NuclearPlant).build()
```

7. Opcional: cambiar los lockers y cajas por los que ya dan botín:

```lua
require(game.ServerStorage.NuclearPlant).containers(game.ServerStorage.InteractiveProps)
```

8. Mirar el resultado y guardar. Después se pueden borrar las mallas importadas.

Para volver atrás:

```lua
require(game.ServerStorage.NuclearPlant).restore()
```

## Qué hace `build()`

- Si falta una malla, avisa y no toca el mapa.
- Se coloca sola a partir del agua del lago del mapa (`Map.Places.ToxicLake.ToxicWater`), con el mismo giro del mapa. Para otro sitio: `.build(CFrame.new(x, y, z))`, con `y` a la altura del suelo.
- Guarda en `ServerStorage.NuclearPlantOriginal` el boceto `PowerPlant`, los barriles del lago, los árboles y rocas que estorban, y el terreno que cambia.
- Aplana el suelo de la central, lo une con el del mapa en un margen de 90 studs, cava el canal y le da al lago su fondo y su orilla.
- `ToxicWater` se queda en su sitio: es el agua del lago y el minimapa la busca.
- Si algo falla a la mitad, devuelve el mapa como estaba.

`restore()` quita la central y devuelve todo, terreno incluido. No hay que borrar `NuclearPlantOriginal` mientras se quiera poder volver atrás.

## Cuánto pesa

| | |
| --- | --- |
| Piezas dibujadas | 9.605 |
| Mallas distintas | 3.532 |
| Triángulos con todo a la vista | 6.365.265 |
| Colisiones, todas cajas invisibles | 11.948 |
| Luces, sin sombras | 606 |
| Hojas de puerta que se mueven | 127 |

Las zonas más pesadas para móvil:

| Zona | Piezas | Triángulos | Colisiones | Luces |
| --- | --- | --- | --- | --- |
| Cerca doble | 961 | 434.261 | 548 | 0 |
| Interior piso 2 | 461 | 412.724 | 303 | 51 |
| Interior piso 1 | 285 | 339.091 | 358 | 37 |
| Zona médica | 410 | 327.956 | 451 | 49 |
| Vehículos de los liquidadores | 391 | 322.390 | 170 | 2 |
| Interior piso 4 | 607 | 305.545 | 254 | 37 |
| Cerca de exclusión | 650 | 234.576 | 156 | 0 |
| Convoy de la entrada | 173 | 232.728 | 70 | 0 |
| Bomberos | 264 | 198.707 | 187 | 12 |
| Convoy del reactor 2 | 123 | 177.790 | 51 | 2 |

- Los 5 pisos del edificio principal suman 1.354.377 triángulos: es el lugar a vigilar primero en un teléfono.
- El lugar debe tener StreamingEnabled activado. Cada zona es un modelo `Nonatomic`, que entra y sale pieza por pieza, y cada puerta es `Atomic`.
- Las piezas pequeñas, delgadas, transparentes o de neón no dan sombra: unas 4.900 de las 9.605 sí.
- El vapor de la torre 1 y el brillo del núcleo son partículas ligeras: 3 por segundo cada uno, más unas chispas.

## Para el juego

En `NuclearPlant.Places`:

- `BossSpawn`: el jefe, junto al reactor 2, con su radio.
- `EnemySpawn`: 170 puntos donde cabe un cuerpo de pie. `kind` dice quién aparece (`Visionary`, saqueadores; `Mutant`; `Worker`, trabajadores) y `group`, el edificio o patio, para llenarlos de uno en uno.
- `Container`: 174 sitios de botín, con el atributo `prop`. `containers()` cambia los que tienen modelo en `InteractiveProps`. Los demás (archivadores, estantes, armeros) quedan como dibujo hasta que el juego decida.
- `Door`, `ArmoredDoor`, `Keypad`, `Shutter`, `Gate`, `Lift`, `Ladder`, `Vehicle`, `Lever`, `Console` y otros, con sus medidas.

En `NuclearPlant.Volumes`, cajas y esferas invisibles sin colisión:

- Etiqueta `RadiationZone`, con `Level` de 1 a 3 (3 es el núcleo del reactor 2).
- Etiqueta `ToxicWaterZone`, en el lago y el canal.

Todavía no hacen daño: el juego da radiación por región del mapa, y falta un script que lea estas zonas.

Puertas (`NuclearPlantDoors`, dentro del modelo):

- Se abren con ProximityPrompt; las blindadas, con su teclado.
- 3 rejas empiezan cerradas con llave (atributo `Locked`): dos en el piso 2 y una en los talleres. El juego decide con qué se abren: `leaf:SetAttribute("Locked", false)`.
- Desde otro script del servidor: `workspace.NuclearPlant.Doors.Move:Fire("Armored1", true)`. El grupo de cada hoja está en su atributo `Group`.
- Las persianas, los ascensores, las grúas y los portones exteriores no se mueven: solo está marcado su sitio.

## Qué está probado y qué no

Probado en el PC, sin Studio, con un intérprete de Luau y un Roblox simulado escritos para esto (`luau.py`, `engine.py`). No son los de Roblox:

- `check()`, `build()`, las puertas, `containers()` y `restore()` corren sin errores.
- Las 9.605 piezas quedan en la posición, el giro y el tamaño del modelo.
- El terreno no asoma dentro de la central ni por la orilla del lago.
- `restore()` devuelve cada objeto y cada celda del terreno, también si `build()` falla a la mitad.
- Los 119 `.fbx`, vueltos a importar en Blender, son iguales al modelo.

Sin probar, porque necesita Studio:

- La importación de las mallas con Import 3D y que conserven su nombre y su centro.
- Cómo se ven las texturas, las luces, el vapor y el brillo del núcleo.
- La unión del terreno a la vista, y que la copia del terreno guarde los materiales propios del mapa.
- El rendimiento real, sobre todo en móvil, y cuánto tarda `build()`.
- Que los enemigos encuentren camino, y las puertas y escaleras con un jugador.

El minimapa no incluye la central: hay que volver a sacarlo después de instalarla.

## Volver a generarla

En `tools/reactor`, con Blender 5.3 y las carpetas de texturas y piezas en `VISIONARY_TEXTURES` y `VISIONARY_LIB`:

```
sh run.sh export.py <carpeta>
sh run.sh test_module.py <carpeta>
sh run.sh test_fbx.py <carpeta>
```

`export.py` borra los `.fbx` que haya en `<carpeta>/mallas` antes de escribir los nuevos.
