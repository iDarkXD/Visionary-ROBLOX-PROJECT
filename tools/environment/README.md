# Acabados regionales de Visionary

## Dead City · Los Ángeles

### Plano de avenidas y parque circular

La versión actual se instala después de MetroPlan, con el mapa cargado y en edición. Usar `require(game.ServerStorage.Environment.Avenues).install()`. Para repartir el trabajo entre llamadas, ejecutar prepare() una vez y grade(1) hasta que devuelva 16. No repetir la instalación sobre el mapa ampliado. El modelo anterior, sus edificios reubicados por referencia, los vehículos y el terreno se respaldan mediante ServerStorage.AvenuesOriginal. Ejecutar Avenues.restore() antes de revertir MetroPlan. Esto reemplaza las zonas generadas y los vóxeles modificados. Guardar aparte cualquier edición manual posterior.

Dead City ocupa 2.340 × 2.340 studs. Cinder Borough ocupa 1.050 × 1.730. El recinto previsto para la central mide 690 × 640 y se registra en ReservedCenter y ReservedSize de County/Plant Approach. La planta mantiene su posición. La selección de deterioro depende de la distancia a la central.

AngelesLayout y CinderLayout contienen los trazados compilados. Para regenerarlos en el repositorio se necesita Python con Shapely 2.1 y ejecutar `python tools/map/avenues.py`. El inventario metro-inventory.txt corresponde al estado anterior de MetroPlan y utiliza coordenadas en décimas de stud. Si cambia esa distribución, actualizar el inventario antes de regenerar. El comando `python tools/map/avenue_preview.py` genera el [plano interactivo](../../previews/Avenues.html) con huellas simplificadas. No requiere conexión.

### Trazado metropolitano y carreteras regionales

Aplicar una sola vez sobre las 100 manzanas completas, con Studio en edición, mediante `require(game.ServerStorage.Environment.MetroPlan).install()`. MetroBlocks reutiliza los edificios existentes, actualiza el punto Entrance y los orienta hacia la calle. MetroRoads genera pavimentos, cruces y calzadas. Los accesos regionales de CountyRoutes, las fábricas de RiverWorks y las ruinas de ReactorDistrict viven en Workspace.Map.County. Los tres anillos representan grados narrativos de deterioro.

Para volver al trazado anterior ejecutar `require(game.ServerStorage.Environment.MetroPlan).restore()` antes de revertir AngelesFringe. ServerStorage.MetroOriginal conserva el modelo previo, posiciones de vehículos, vegetación y 16 recortes de terreno. La restauración sustituye Angeles y County y vuelve a aplicar esos recortes en orden inverso. Respaldar primero cualquier cambio manual realizado sobre las zonas generadas. El generador presupone los emplazamientos y la rotación actuales del mapa.

### Periferia de 100 manzanas

Sobre la ampliación de 72 manzanas, ejecutar en edición `require(game.ServerStorage.Environment.AngelesFringe).install()`. Motor Row añade ocho manzanas comerciales, Midtown seis de uso mixto y Hills catorce residenciales. Las 91 construcciones nuevas son exteriores. Las calles se unen al perímetro anterior sin superponer asfalto. Las cuatro franjas se guardan por separado en ServerStorage.AngelesFringeBackup.

Para regresar a las 72 manzanas, ejecutar primero `require(game.ServerStorage.Environment.AngelesFringe).restore()`. Se retira OuterDistricts.Fringe y se restauran las franjas de terreno en orden inverso. Conservar las ediciones manuales de esas zonas antes de restaurar.

### Ampliación exterior

Después de construir el centro, ejecutar en edición `require(game.ServerStorage.Environment.AngelesExpansion).install()`. El módulo copia el centro actual con sus interiores, extiende la cuadrícula a 9 × 8 manzanas y añade edificios vacíos con ShellOnly. La red mide 1.647 × 1.520 studs entre los ejes de las avenidas exteriores. AngelesFacades aplica vidrio y desgaste a todos los edificios. AngelesSite nivela la periferia y conserva una transición hacia el terreno existente.

Para deshacer la ampliación, ejecutar `require(game.ServerStorage.Environment.AngelesExpansion).restore()` antes de usar DeadCity.restore o regenerar el mapa. ServerStorage.AngelesOriginal guarda el centro anterior, el perímetro, los elementos naturales retirados y una copia de los vóxeles. Al restaurar se reemplaza la ciudad ampliada y el terreno de la región guardada, incluido el centro. Conservar aparte cualquier edición manual posterior antes de restaurar.

### Centro original

En edición, instalar la biblioteca PBR y cargar Town.Reclamation, Map.Places.City, Map.Wilds y el cliente GroundCover. Ejecutar `require(game.ServerStorage.Environment.DeadCity).install()`. El módulo conserva las calles del terreno, el perímetro y los coches. Traslada los edificios anteriores, escombros y autobuses a ServerStorage.DeadCityArchive. Para volver al trazado anterior, ejecutar `require(game.ServerStorage.Environment.DeadCity).restore()`. La reinstalación sustituye Angeles completo. Guardar fuera de ese modelo las ediciones manuales que se deseen conservar.

DeadCity contiene las 24 manzanas, las avenidas y las plazas. AngelesBuilding genera las fachadas y los pisos altos escénicos. AngelesRooms combina interiores propios con CityKit. AngelesWear aplica deterioro y vegetación. Las 71 plantas bajas tienen un punto Entrance en coordenadas de mundo. RegionalMaterials omite el conjunto generado porque sus acabados se asignan al construirlo. Al regenerar el mapa base desde MapBuilder, restaurar primero la ciudad anterior e instalar de nuevo al finalizar.

## Biblioteca PBR y aplicación regional

Abrir [el catálogo local](../../previews/PBR.html) en un navegador. Incluye capturas, filtros y enlaces a los paquetes de Creator Store. Los números reflejan la primera aplicación. Las imágenes se referencian por ID en Roblox. Los nombres describen el uso artístico de la receta. Por ejemplo, la rejilla metálica simula cristal armado y una textura de hielo simula cristal tintado. Las cuatro muestras de cristal usan Plastic porque Studio rechazó Glass como base de MaterialVariant. Se reservan para paneles decorativos. No reemplazan ventanas.

En modo edición, con Environment en ServerStorage y el mapa completo cargado, ejecutar en la barra de comandos de Studio

```lua
local env = game.ServerStorage.Environment
local library = require(env.MaterialRegistry)
print(library.install())
print(require(env.RegionalMaterials).apply())
```

El primer comando de instalación reconstruye los paneles de ServerStorage.VisionaryMaterials e instala las variantes en MaterialService. Para ver un panel, clonar el modelo en Workspace y observar desde +Z local. La segunda operación usa RegionalProfiles para seleccionar acabados compatibles en Town y Map.Places. Omite piezas ya tratadas. Pyramid conserva su arenisca. Mantener NV_RegionalOriginals en ServerStorage junto al mapa para revertir.

Para cambiar las reglas, ejecutar primero `print(require(game.ServerStorage.Environment.RegionalMaterials).restore())`. Devuelve el número de conflictos conservados para revisión manual. Con cero conflictos, actualizar los módulos y volver a aplicar en una sesión de edición nueva para evitar la caché de require. La compilación de Environment incluye los módulos. El mapa y los respaldos viven en el lugar de Studio.

Para pintar una pieza de madera compatible a mano se puede usar `library.paint(part, "Timber_AgedOak", "Devastated", 0.82)`. La pintura manual queda fuera del respaldo regional. La función devuelve el identificador del acabado aplicado. Los seis estados son Pristine, Worn, Abandoned, Ruined, Contaminated y Devastated. MaterialRegistry.finish elige conjuntos PBR compatibles de la biblioteca según el estado. Si no hay sustitución mantiene los mapas originales y aplica el tinte correspondiente.

StructuralDamage asigna Devastated a las zonas de impacto de PowerPlant, a ciertas fachadas de City y a fragmentos quemados o rotos de Town.Reclamation. Durante la aplicación regional, añade relieves en NV_Fractures bajo muros seleccionados. No editar esas carpetas a mano porque restore las regenera en la siguiente aplicación. Para actualizar un mapa que ya tenía cinco estados, ejecutar restore antes de apply. Las piezas con conflictos quedan intactas.

High muestra todo el relieve. Medium conserva grietas principales y núcleos expuestos. Low oculta el relieve y desactiva las variantes de las superficies etiquetadas. Los detalles siguen presentes al cargar la zona, sin colisión, contacto ni consultas físicas. El relieve simula desprendimientos sin abrir huecos transitables.

## Fase 9 · Desgaste del pavimento

En Studio, ejecutar `require(game.ServerStorage.Environment.PavementWear).install()` en edición tras crear East Avenue, Reclamation y la plaza. El módulo usa Client.GroundCover para las hierbas. Regenera Workspace.Town.PavementWear y oscurece cuatro superficies de asfalto. Antes de reinstalar, guardar fuera de la carpeta las modificaciones manuales.

Los baches simulan profundidad con bordes, grava y sombras sobre el pavimento original. No se altera la física de circulación. Las dos rampas usan sus propios ejes locales. Low conserva el contorno de los baches, los parches y las grietas principales. Medium añade juntas, humedad y vegetación. High incorpora gravilla y ramificaciones finas.

Para revertir el cambio, ejecutar `require(game.ServerStorage.Environment.PavementWear).remove()`. Se restauran los colores guardados en NV_PreWearTint y se conserva el desgaste anterior de TownUrbanWear.

## Fase 9 · Césped y maleza

Climate inicia GroundCover en el cliente y comparte la cuadrícula de Map.Lands. Las plantas aparecen en Play dentro de Workspace.LocalGroundCover. La distribución se repite por coordenada en celdas de 5,5 studs. Se comprueban la superficie del terreno y la pendiente. Se conserva la hierba nativa. Los perfiles incluyen pastos, espigas, helechos, juncos y matas secas. La capa se retira en el menú.

| Calidad | Radio en studs | Grupos como máximo | Piezas visibles como máximo |
|---|---:|---:|---:|
| Low | 14 | 8 | 75 |
| Medium | 21 | 21 | 225 |
| High | 29 | 41 | 580 |

Estos límites solo corresponden a la capa cercana. La vegetación fija de la plaza y el estanque se genera aparte con `require(game.ServerStorage.Environment.WildBeds).install()` en edición. Requiere StarterPlayer.StarterPlayerScripts.Client.GroundCover. Usa las plantas Weed de Square como puntos de partida y conserva los cultivos. Antes de reinstalar, copiar cualquier ajuste manual fuera de Square.WildBeds. Para recuperar la maleza anterior, ejecutar `require(game.ServerStorage.Environment.WildBeds).remove()`.

## Fase 9 · Arbolado y flores

Botany se ejecuta en Studio en modo edición, después de reconstruir el terreno y plantar el mapa. Requiere los modelos de ServerStorage.TownCanopies, MaterialLibrary y la hoja IvyLeaf de Town.EastDistrict. Es una pasada de edición independiente de MapWilds. Al regenerar el mundo, ejecutar de nuevo en la barra de comandos.

```lua
local botany = require(game.ServerStorage.Environment.Botany)
botany.install(workspace.Town)
botany.install(workspace.Map)
```

También se puede usar una carpeta como workspace.Map.Wilds. Cada instalación regenera los modelos NV_Canopy y NV_Bloom del ámbito indicado. Copiar aparte cualquier ajuste manual antes de repetirla. Para revertir usar `botany.remove(workspace.Map)` y `botany.remove(workspace.Town)`. Las transparencias originales se guardan en NV_BotanyHidden. Los árboles que ya llevan Canopy conservan su modelo.

Los árboles conservan sus piezas de colisión y su giro. La altura visual se calcula por raycast contra Terrain. La corteza de roble y pino utiliza las texturas del modelo con tintes de MaterialLibrary. Las acacias usan el tono Cedar. La madera muerta varía entre quemada, húmeda, salina, helada y seca. Las palmeras combinan segmentos de madera con hojas dobladas. Los pétalos individuales y el polen se muestran en Medium y High, las hojas del tallo en High. Low conserva la silueta central y el tallo.

## Fase 9 · Arbustos exteriores

En edición, `require(game.ServerStorage.Environment.TownShrubs).install()` genera Workspace.Town.TownShrubs a partir de los arbustos visibles y sin colisión del exterior. El método `remove()` retira el conjunto y restaura la transparencia guardada en NV_ShrubOriginal. Guardar cualquier ajuste manual fuera de esa carpeta antes de volver a instalar.

El módulo reutiliza la malla y textura de Leaves de Town.Reclamation. Cada arbusto tiene una copa central en Low, dos ramas adicionales en Medium y seis extremos más en High. SurfaceQuality controla estas capas. Los originales ocultos por el deterioro, los cultivos y el invernadero quedan fuera del cambio. Para reajustar tras mover el suelo, ejecutar install de nuevo.

## Fase 8 · Ambiente de Town

DayNight inicia el módulo cliente TownAtmosphere. Se pausa con el menú y usa ClockTime, LowGraphics y FineSurfaces. Los efectos se crean durante Play en Workspace.TownAtmosphere y se retiran al alejarse. Las farolas con la etiqueta NightLight siguen bajo el control de NightLights.

| Calidad | Ventanas iluminadas | Zonas de polvo | Sombras locales adicionales | Filtraciones |
|---|---:|---:|---:|---|
| High | Hasta 2 | Hasta 3 | Hasta 1 | Humedad y gotas |
| Medium | Hasta 1 | Hasta 1 | 0 | Solo humedad |
| Low | 0 | 0 | 0 | Ninguna |

Las gotas usan los pivotes de cinco escenas de InteriorDamage y una comprobación vertical del suelo. La luz diurna usa las piezas Pane de las viviendas, la biblioteca, la clínica y la cantina. Para revisar las transiciones en Play, variar DayOffset temporalmente como indica DayCycle y restaurar el valor original al terminar.

## Fases 6 y 7 en Town

Para reproducir el montaje en el mapa original con Town.Reclamation y los materiales instalados, ejecutar en edición sobre una copia del lugar. Los módulos reemplazan sus propias carpetas generadas. Duplicar fuera de ellas cualquier cambio manual antes de reinstalar.

```lua
local env = game.ServerStorage.Environment
require(env.PublicSpaces).install()
require(env.InteriorDamage).install()
require(env.TownStories).install()
```

TownStories completa ambas fases. Guarda 35 modelos en Workspace.Town.TownStories. Cada pivote corresponde al suelo o al mostrador local. Furnishings contiene mobiliario y Aftermath contiene daños sin colisión. Los 17 puestos usan los muebles de PublicSpaces, así que solo llevan Aftermath. Para retirar esta ampliación usar `require(game.ServerStorage.Environment.TownStories).remove()`.

Las cinco viviendas se ordenan por la posición X del suelo. De oeste a este corresponden a Seamstress, Last broadcast, Nursery, Departure y Registrar. Revisar esta asignación antes de mover casas o añadir otras. Los otros espacios incluyen la cantina, los recreativos, la capilla, el gimnasio, la tienda, el invernadero, el taller, dos puestos de atención y cuatro torres. Las escenas son decorativas. No generan botín ni modifican las misiones.

## Daños interiores

En modo edición, ejecutar `require(game.ServerStorage.Environment.InteriorDamage).install()` para regenerar las diez escenas de `Workspace.Town.InteriorDamage`. El método `remove()` retira solo esa carpeta generada. Guardar cualquier adaptación manual fuera de ella antes de reinstalar. El módulo reutiliza texturas y vegetación de Town.Reclamation.

Para reutilizar un conjunto, duplicar su modelo fuera de la carpeta y colocar el pivote sobre el suelo. Los techos se ajustan a la altura de origen mediante el parámetro `h` de `breach`. Los daños son visuales y no alteran las colisiones. Low conserva las siluetas principales, Medium incorpora suciedad y cables, High suma escombros pequeños y vegetación secundaria.

## Edificios públicos y módulos de ciudad

En Studio, abrir `ServerStorage.CityInteriors`. Cada carpeta contiene 21 modelos independientes y un modelo `Example`. Para probar una sala completa, duplicar `Example` en Workspace y colocar su pivote al nivel del piso terminado. Los modelos miran al eje Z positivo local. Las variantes se guardan fuera del mundo jugable.

| Carpeta | Ejemplo | Acabados |
|---|---|---|
| Town | Recepción comunitaria | Madera y metal verde |
| LosAngeles | Oficina de urbanismo | Azul, persianas y conductos |
| LasVegas | Habitación de hotel | Burdeos, latón y alfombra |

RoomBay mide 24 × 24 studs, con altura entre pisos de 12 y una entrada de 8. Al apilar unidades, dejar una sola losa compartida. StairFlight necesita un hueco abierto de 7 × 20 y un descanso superior de 7 × 5. LiftLobby representa las puertas cerradas de un ascensor fuera de servicio. No incluye transporte. Marquee y EvacuationMap se colocan por su centro en una pared. Scale y SalesLedger se colocan sobre un mostrador.

Para construir una copia con otra rotulación desde la barra de comandos, en modo edición, con una pieza de suelo seleccionada:

```lua
local floor = game:GetService("Selection"):Get()[1]
assert(floor and floor:IsA("BasePart"))
local kit = require(game.ServerStorage.Environment.CityKit)
local desk = kit.make("Reception", "LasVegas", "HOTEL   /   CHECK IN")
desk:PivotTo(floor.CFrame * CFrame.new(0, floor.Size.Y / 2, 0))
desk.Parent = workspace
```

La distribución de Town se define en `PublicSpaces.lua`. En edición, `require(game.ServerStorage.Environment.PublicSpaces).install()` regenera las carpetas PublicRooms de los edificios y el catálogo CityInteriors. Antes de regenerar, guardar los cambios manuales fuera de esas carpetas. `.remove()` retira solo las instancias generadas de Town. Las plantillas requieren las variantes de MaterialService para mostrar sus acabados completos. Sin ellas conservan el material básico.

El Archivo Cívico y East Exchange conservan sus núcleos de escalera, huecos y mostradores originales. Las posiciones se expresan desde el centro de la cara superior de Foundation. Comprobar el ancho de paso al cambiar las dimensiones de una planta o al reutilizar el esquema en otro edificio.

## Interiores

En edición, `require(game.ServerStorage.Environment.Interiors).install()` reconstruye TownInteriorDetails y marca las superficies de impresión en Town. Usar `.remove()` para retirar esta capa y sus etiquetas antes de mover muebles. No incluir elementos manuales dentro de la carpeta generada.

Las etiquetas NV_Print indican al módulo de cliente InteriorPrint qué carátulas, registros, documentos y rótulos crear en partida. Los dibujos utilizan SurfaceGui y mantienen la iluminación de la escena. Solo se generan a menos de 30 studs, con un máximo de 56 en High, 24 en Medium y ninguna en Low. Las etiquetas de las cajas son decorativas y no indican el contenido de loot.

## Detalles arquitectónicos

Usar `require(game.ServerStorage.Environment.ArchitectureWear).install()` con Play detenido para regenerar TownArchitectureWear y `.remove()` para retirar solo esa carpeta. El módulo trabaja sobre piezas estáticas y usa las imágenes de Town.Reclamation. Si se mueve un edificio o se cambia el ángulo de una puerta, regenerar la capa. Para evitar perder ediciones manuales, conservarlas fuera de TownArchitectureWear.

En Low se mantienen los soportes del tejado, las chapas, los remates rotos y los tablones de ventanas. Medium incorpora herrajes y manchas. High añade remaches, pliegues de las chapas y fisuras de los cristales.

## Desgaste urbano

En modo edición, `require(game.ServerStorage.Environment.UrbanWear).install()` reconstruye únicamente la carpeta generada TownUrbanWear de Town. Usar `.remove()` para retirar esa capa. Los modelos originales y las copias de seguridad de materiales permanecen intactos. Mover los detalles hechos a mano fuera de esa carpeta antes de regenerar.

El generador reutiliza texturas y enredaderas de Town.Reclamation. Requiere la geometría de Square, PlazaPaving y East Avenue. SurfaceQuality controla la visibilidad de los elementos etiquetados NV_UrbanDetail. El nivel 1 conserva manchas junto a juntas y drenajes de la plaza, el 2 añade reparaciones y grietas, y el 3 activa la vegetación adicional y el desgaste fino.

Herramienta de edición. Desde la raíz del proyecto, ejecutar `rojo build tools/environment.project.json -o Environment.rbxm` e importar la carpeta en ServerStorage si aún no existe. Los módulos no se ejecutan en partida.

En la barra de comandos de Studio, con Play detenido, se puede consultar una propuesta sin modificar la escena.

```lua
local finishes = require(game.ServerStorage.Environment.Finishes)
local plan = finishes.plan(workspace.Map.Places.Bunker, "Bunker")
print(#plan)
```

El piloto de Town ya está aplicado si existe TownFinishesOriginals en ServerStorage. Para revertirlo se usa la siguiente llamada. Devuelve la cantidad restaurada y los conflictos pendientes. Las piezas modificadas posteriormente conservan sus cambios y su respaldo.

```lua
local storage = game.ServerStorage
print(require(storage.Environment.Finishes).restore(storage.TownFinishesOriginals))
```

Para volver a aplicar el piloto tras restaurar, usar `require(game.ServerStorage.Environment.Finishes).townPilot()`. Nunca borrar el respaldo con el piloto activo. Guardar el lugar junto con ServerStorage. El archivo docs/town-originals.psv conserva además un inventario externo por ruta y posición en studs.

## Texturas de Town

Si existe TownTextureOriginals, primero ejecutar `print(require(game.ServerStorage.Environment.TownTextures).restore())`. Debe devolver cero conflictos antes de restaurar los colores del piloto. Al revertir las piezas, las variantes quedan disponibles para reutilizarlas en MaterialService. Para reinstalarlas sobre el piloto usar `require(game.ServerStorage.Environment.TownTextures).apply()` una sola vez en modo edición.

SurfaceQuality usa la etiqueta NV_TownSurface y el atributo NV_Surface. Low Graphics prioriza los materiales básicos de Roblox. Con Low Graphics apagado, Medium conserva las variantes arquitectónicas y High añade los detalles del mobiliario. El cliente conserva las preferencias mediante FineSurfaces y LowGraphics. El modo no cambia la resolución de las imágenes ni modifica las mallas con SurfaceAppearance.

TextureMaps registra los recursos usados en cada variante. Los mapas proceden del [pack de SteaveTech](https://create.roblox.com/store/asset/11143672263), [metales de ZadonoAce](https://create.roblox.com/store/asset/12484161802), [lona](https://create.roblox.com/store/asset/115621793880207) y [tejido](https://create.roblox.com/store/asset/14352513188). Solo se utilizan referencias a imágenes.

MaterialLibrary contiene recetas de color sobre el material físico original y variantes PBR ya instaladas. RegionalProfiles usa los nombres de Map.Places. Camp representa a los Visionaries, City a Dead City y Desert a la futura zona de casinos. FrozenPine se aplica a árboles Pine en Snow y RadioTower. Los perfiles no crean geometría. Las mallas con apariencia propia quedan fuera del piloto.

El inventario docs/environment-baseline.json cuenta piezas con Transparency menor que 1, agrupadas por variante o material, y apariencias de superficie. Excluye el terreno de vóxeles. Es una referencia anterior a RegionalMaterials.
