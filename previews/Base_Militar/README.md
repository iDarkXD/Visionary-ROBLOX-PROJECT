# Base militar del aeropuerto

La base completa, hecha en Blender con las texturas del proyecto. 1 unidad = 1 stud. Ocupa 1200 x 900 studs dentro de la muralla y 1340 x 1050 con su terreno.

## Archivos

- `Base_Militar.blend`: todo el modelo, con las texturas dentro y cada zona en su colección. No está en git porque pesa más de lo que GitHub admite.
- `mallas/*.fbx`: las 2488 mallas, por zonas. Ninguna pasa de 16.300 triángulos (Roblox admite 20.000).
- `mallas/imagenes/`: las pantallas, los mapas y el emblema.
- `AirBase.rbxmx`: el módulo que arma la base en Studio, con las posiciones, colisiones, luces, puertas y lugares.
- `Base_Militar_texturas.txt`: las MaterialVariants que usa.
- `renders/`: imágenes de cada zona.

## Qué hay

| Lugar | Contenido |
| --- | --- |
| Piso 1 | Lobby, campo de tiro con extracción de humo, lockers con duchas y baños, 2 vestíbulos, control de seguridad, sala de la compuerta del subsuelo (extremo este, área restringida) y muelle de carga |
| Piso 2 | Armería principal, sala médica principal, taller de armas y mini bodega de recursos |
| Piso 3 | Sala de comando (abre la compuerta), mapa estratégico, general, coronel, comandantes y sargentos |
| Piso 4 | Control de Phalanx, Patriot, Rheinmetall, puertas de toda la base, y radar y servidores |
| Subsuelo | Piezas de vehículos, piezas de armas, munición, equipaje militar, chalecos y cascos, medicinas, 2 quirófanos, accesorios de armas y bodega general. Escalera de emergencia en el extremo oeste, que solo se abre desde dentro |
| Entre pisos | 2 escaleras y un montacargas averiado, del piso 1 al 4 |
| Exterior | 6 barracks, comedor con cocina, 2 bloques de baños y duchas, 2 hangares de aviones, 2 de helicópteros, 2 de tanques, torre de control, pista, combustible, generadores con su tanque de diésel, Patriots, patio de contenedores, pista de obstáculos y zona del Juggernaut |

## Daños

- La onda llegó desde la central nuclear, justo al este (la muralla este queda a unos 1300 studs del reactor), con más fuerza cuanto más al este. Derrumbó la esquina noreste del último piso y del techo del edificio principal, abrió muros en los pisos 2 y 3 y en los hangares del extremo este, arrancó chapas de los techos, reventó vidrios, quemó un tanque de combustible, torció la torre de agua, las antenas y el asta, y tumbó postes y vehículos.
- El Juggernaut vive en el patio central: abrió un boquete en el muro norte del edificio principal, por los lockers, golpeó otros muros y hundió el suelo. Hay barricadas volcadas y vehículos quemados.
- Los huecos de la muralla exterior están solo en el borde de arriba. Las entradas siguen siendo 2.
- Las grietas, los escombros y el polvo están en sus propias zonas (`Daños ...`) y no tienen colisión, salvo los escombros grandes de la muralla.
- Sin daños: `AIRBASE_DAMAGE=0` al correr `tools/airbase/export.py`.

## En pausa: no exportar todavía

Desde el 2026-12-26 no se sube, importa ni instala nada en Roblox hasta que iDark avise.

`AirBase.rbxmx`, `Base_Militar_texturas.txt`, el zip y `mallas/` son **anteriores** a los cambios por la moderación, y `mallas/imagenes/target.png` todavía es la silueta. Antes de usarlos hay que volver a correr `tools/airbase/export.py`. `Base_Militar.blend` sí está al día; `Base_Militar_anterior.blend` (solo en el PC) es la versión de antes.

Lo que cambió:

- El campo de tiro tiene dianas de círculos, sin siluetas de personas.
- La malla y las rejillas ya no usan su mapa de metal, que era una cuadrícula en blanco y negro. En Studio serán variantes nuevas, `MallaCentral_Negra_0`, `RejillaCentral_Galvanizada_0` y `RejillaCentral_Negra_0`: las mismas imágenes de `MallaTitanio` y `RejillaMetalica`, sin el mapa Metalness. Si no están, se ven con metal liso.
- El cobre usa `AceroSolido_Natural_0` teñido, en lugar de `CobrePatina`.

## Instalar en Studio

Hacerlo primero en una copia del lugar.

1. Instalar las MaterialVariants de los zip de texturas (las de `Base_Militar_texturas.txt`). Las que falten se ven con el material de Roblox más parecido y su color.
2. Importar los `.fbx` de `mallas/` con Import 3D (unidad: Studs, sin cambiar los ejes). Esto sube las mallas a la cuenta de Roblox.
3. Arrastrar `AirBase.rbxmx` a ServerStorage.
4. En la barra de comandos:

```lua
require(game.ServerStorage.AirBase).build()
```

La base queda centrada donde está el aeropuerto y girada como el resto del mapa: la pista al norte y la puerta de vehículos al sur. Para otro sitio: `.build(CFrame.new(x, y, z) * CFrame.Angles(0, math.pi / 2, 0))`, con `y` a la altura del suelo. El mapa está girado 90° en el mundo; sin ese giro la base quedaría de lado. Después se pueden borrar las mallas importadas.

`build()` aplana el terreno, cava el subsuelo y guarda lo que había en `ServerStorage.AirBaseOriginal`. Para volver atrás: `require(game.ServerStorage.AirBase).restore()`.

Para cambiar los lockers, cajas y armeros por los que ya dan botín (los de `InteractiveProps`):

```lua
require(game.ServerStorage.AirBase).containers(game.ServerStorage.InteractiveProps)
```

Los bunk chests y los encimeros son solo exteriores. Su sitio está marcado en `AirBase.Places` con el atributo `prop`.

Las imágenes de `mallas/imagenes` se suben aparte y su id se escribe en `AirBase.PICTURES`, por ejemplo `AirBase.PICTURES.emblem = "rbxassetid://123"`, antes de `build()`. Sin ellas las pantallas quedan lisas.

## Para el juego

- `AirBase.Places`: `BossSpawn` (Juggernaut, radio 40), `Container`, `Defense` (Phalanx, Patriot, Rheinmetall), `Guard`, `Door` y `Control`.
- Las puertas de la base empiezan abiertas. La compuerta y la puerta blindada de su sala empiezan cerradas y se abren juntas, con el grupo `Hatch`. Se mueven desde los puestos del piso 4, y la compuerta también desde el piso 3. Dos palancas de emergencia, una al pie de la bajada y otra en la sala de la compuerta, solo la abren y solo desde dentro. Desde otro script del servidor: `workspace.AirBase.Doors.Move:Fire("Hatch", true)`. Grupos: `Vehicles`, `Aircraft`, `Hangars` y `Hatch`.
- Los puestos de Phalanx, Patriot y Rheinmetall solo avisan, con el evento `Used` (jugador, sistema). Lo que hacen las defensas lo decide el juego.
- Las puertas de las salas no se mueven todavía: `Places` marca cada una con `Door`, su ancho y su alto. La de la escalera de emergencia lleva además `exit_only`: el juego debe abrirla solo desde dentro, porque si no se entra al subsuelo sin la compuerta.
- El montacargas no funciona: `Places` marca su cabina (`Lift`) y la puerta de cada piso (`LiftDoor`), por si más adelante se quiere reparar.

## Volver a generarla

`tools/airbase/export.py`, con Blender 5.3. Necesita las carpetas de texturas y de piezas en `VISIONARY_TEXTURES` y `VISIONARY_LIB`.

Antes de exportar conviene correr `coherence.py` (objetos que se atraviesan, tapan puertas o tapan ventanas) y `audit.py` (piezas flotando y lugares a los que no se llega).
