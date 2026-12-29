# Paquetes visuales

El manifiesto es src/shared/ContentPack.lua. Mantener enabled = false hasta revisar la entrega. Los originales permanecen en ReplicatedStorage. No editar los identificadores del inventario ni SaveCodec al cambiar nombres de archivos.

1. Revisar el material recibido fuera del juego. Importar solamente datos sin scripts a ReplicatedStorage/AssetPacks/<version>/<grupo>/<nombre>. Usar una carpeta de versión nueva e inmutable. El registro comprueba los descendientes al seleccionar modelos, no protege contra scripts que ya hayan arrancado al importar.
2. Declarar version y los reemplazos individuales en assets. La clave es el nombre que buscaba el juego en cada grupo. El valor name identifica el nuevo recurso. Conservar pivote, escala y ejes. Para armas, +X hacia el cañón y +Y arriba. Usar required para nombres adicionales como BoltCarrier. Mantener las piezas del kit, puntos de agarre, rieles, Magazine y los sufijos Lens o Glass de las miras.
3. ItemModels cubre mano, espalda e inventario. WornModels requiere Limb en cada pieza. GearUpgrades y WeaponAccessories usan modelos con piezas. Cada entrada de Skins es una carpeta con SurfaceAppearance Wood, Metal y Polymer. Usar thermal por id de prenda con los campos de SurvivalCatalog (warmth, coverage, waterproof, windproof).
4. Para un arma nueva registrar un id inédito en WeaponCatalog y generar sus datos de montaje con tools/kit/make_lua.py. Entregar también un modelo base para el caso de desactivar el paquete. Si cambian los anclajes de un arma existente hace falta revisar el kit antes de habilitarla.
5. Para animaciones conservar la clave lógica, duración y bucle actuales. Usar un id de cuerpo nuevo, único y autorizado para la experiencia. Poner los módulos de datos revisados con el nombre clip en src/client/FirstPerson y src/client/WeaponMotions cuando existan sus equivalentes originales. Conservar el ritmo de las piernas de LegPoses. Nunca ejecutar módulos de la carpeta importada.
6. En Studio comprobar require(game.ReplicatedStorage.Shared.AssetRegistry).Audit() en servidor. La lista debe quedar vacía incluso antes de activar. En cliente usar el siguiente fragmento para comprobar las animaciones antes de activar.

```lua
local api = require(game.Players.LocalPlayer.PlayerScripts.Client.PackAnimations)
local pack = require(game.ReplicatedStorage.Shared.ContentPack)
print(api.Resolve(pack.animations).issues)
```

7. Activar enabled en una prueba privada, reiniciar Play y revisar Output, iconos, accesorios, manos, espalda, recarga y observador remoto. Probar tests/content_pack.lua y tests/server_modules.lua en servidor y tests/pack_animations.lua en cliente con la base original. Las pruebas usan copias y resultados de descarga simulados.
8. Para revertir quitar la entrada o desactivar enabled y reiniciar la sesión. Las plantillas ausentes o incompatibles usan la base. Una animación que falla al precargar en cinco segundos o al crear la pista vuelve al original. Revisar visualmente permisos, texturas descargadas, alineación y tiempos reales. La validación estructural no garantiza que Roblox entregue cada malla o textura.
