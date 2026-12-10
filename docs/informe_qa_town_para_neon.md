# Informe de QA del pueblo para Neon

**Proyecto** — Visionary Roblox Project  
**Fecha** — 10 de diciembre de 2026  
**Estado** — El pueblo está construido en Studio y comprobado con un jugador en PC. Faltan las pruebas en móvil y con varios jugadores. Al ser un lugar de Team Create, Roblox guarda los cambios por sí solo; no se ha publicado.

## Qué hay

El pueblo es la zona segura del centro del mapa, según el dibujo: una plaza de losas rotas rodeada por un anillo de edificios y barricadas, con cuatro salidas. Se aparece en la plaza, mirando al ayuntamiento.

| Dónde, en el dibujo | Qué |
| --- | --- |
| Norte | **Ayuntamiento**, con la torre del reloj y la bóveda en el porche |
| Noreste | Puerta del bosque, contenedores y **campo de tiro** |
| Este | **Tienda** y puerta del coliseo |
| Sureste | **Misiones**, con una terraza a la que se sube por la escalera exterior |
| Sur | **Puerta principal**, entre dos fuertes con azotea |
| Suroeste | **Arcade** |
| Oeste | Puerta de la base militar, con un autobús de muralla |
| Noroeste | **Refugio**, depósito de agua y **taller** |

Se puede entrar en el campo de tiro, el arcade, el refugio y el taller, y subir a la terraza de misiones, a los fuertes y a las torres de vigilancia. El ayuntamiento, la tienda y el interior de misiones están cerrados. Lo único que tiene función es la bóveda; lo demás es decorado.

Fuera hay un anillo de terreno con bosque al norte, nieve al noreste, jungla al suroeste y desierto en el resto. Termina en colinas y en un muro invisible, a la espera de las otras zonas.

## Cambios

- **Mapa.** Modelo `Workspace.Town` y su terreno, alrededor de (0, 24, 2500). Los dibujan los módulos de [tools/town](../tools/town): se copian a Studio y se ejecuta `TownBuilder.Install()`. Volver a ejecutarlo **borra los retoques hechos a mano** en ese modelo.
- **Orientación.** El norte del dibujo es −X en el mundo, para que la primera vista al salir del menú sea el ayuntamiento.
- **Luz.** El día es más cálido, con neblina y nubes como las del menú ([DayNight.lua](../src/client/DayNight.lua) y las propiedades de `Lighting`). De noche se encienden farolas, ventanas y carteles ([NightLights.lua](../src/client/NightLights.lua)).
- El menú, la cámara y el puntero no se han tocado. El mundo de pruebas anterior sigue donde estaba.

## Rendimiento

Medido en PC con `SceneAnalysisService`, desde el punto de aparición y con los cofres de prueba a la vista.

| Vista | Triángulos | Llamadas de dibujo |
| --- | --- | --- |
| Menú, a calidad máxima (referencia) | 426.000 | 206 |
| Pueblo a mediodía, a calidad máxima | 377.000 | 461 |
| Pueblo al atardecer, a calidad máxima | 427.000 | 515 |
| Pueblo de noche (20 h), a calidad máxima | 473.000 | 583 |
| Pueblo a calidad baja, sin sombras | 109.000 | 155 |

A calidad máxima el pueblo cuesta tantos triángulos como el menú, pero más del doble de llamadas de dibujo. Más de la mitad de todo ello son sombras, que Roblox deja de dibujar cuando baja la calidad, como hace en los móviles modestos. Los cofres de prueba, que solo aparecen en Studio, suman al menos 70 llamadas.

Para llegar ahí se usan pocos materiales, se repiten los mismos árboles, solo dan sombra las piezas grandes y las 36 luces se encienden únicamente de noche y sin sombras.

## Verificación realizada

- `rojo build` y las **42 comprobaciones** de `python tests/camera_simulation.py` pasan.
- El recorrido automático de Roblox llega andando desde la aparición a todos los edificios, a las cuatro salidas, a las azoteas, a las torres de vigilancia y al terreno exterior. El personaje recorrió de verdad la puerta principal, la terraza de misiones y la bóveda.
- La muralla no tiene huecos: solo se abre por las cuatro salidas.
- `TestWorld.IsSafePosition` da verdadero en todo el pueblo, hasta pasar las puertas, y falso desde 165 studs del centro.
- Las 136 luces se encienden al anochecer y se apagan de día. La bóveda ofrece su «Open».
- De noche, a 205 studs del centro, aparecieron tres zombis; ninguno dentro de la zona segura. El personaje reapareció después en la plaza.
- **Output** no muestra errores nuevos. Sí un aviso inofensivo, *More than one Cloud instance*, porque el menú añade sus nubes a las del mapa.

Sin comprobar: móvil, mando y varios jugadores.

## Pruebas en Studio

| Prueba | Resultado esperado |
| --- | --- |
| Pulsar **Play Multiplayer** y caminar por la plaza | Se aparece ante la fuente, con el ayuntamiento enfrente. No se tropieza con las juntas de las losas. |
| Entrar en el campo de tiro, el arcade, el refugio y el taller. Subir a la terraza de misiones, a los fuertes de la puerta principal y a las torres de vigilancia | Se entra, se sube y se baja sin atascarse. Nadie cae a través del suelo. Anota si se puede salir del pueblo saltando la muralla. |
| Abrir la bóveda del ayuntamiento | Se abre como la del mundo de pruebas anterior. |
| Salir por cada puerta y volver, de día y de noche | Fuera aparecen zombis alrededor; ninguno entra en el pueblo. |
| Alejarse del pueblo hasta el borde, en varias direcciones | Se llega a las colinas y un muro invisible impide caer. |
| Esperar al anochecer y al amanecer en la plaza | Las luces se encienden y se apagan, y la luz cambia sin saltos. |
| Repetir el paseo en un móvil de gama baja, y con varios jugadores | Se mueve con fluidez. Anota los puntos donde baje. |

## Decisiones pendientes

- Sitio definitivo del pueblo, su escala y hasta dónde llega la zona segura (ahora, 158 studs). Son constantes en [TownBuilder.lua](../tools/town/TownBuilder.lua).
- Qué se hace con el mundo de pruebas anterior, que sigue en el origen del mapa. Ya no se aparece en él.
- Dónde empieza cada una de las otras zonas, en lugar de las colinas.
- Qué hace cada edificio, y cuál es el área AFK.
- Al entrar desde el menú, la cámara conserva la dirección del menú en vez de la del punto de aparición. Por eso se orientó así el pueblo. Si se corrige la cámara, la aparición ya mira al ayuntamiento.
