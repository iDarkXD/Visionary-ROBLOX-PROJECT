# Legiones y consola de operaciones

## Roles del equipo

El servidor consulta `src/server/StaffRoles.lua`. Cada entrada usa el UserId numérico de Roblox y un único rol. Los nombres visibles no otorgan permisos. Una asignación explícita prevalece sobre los permisos anteriores, también en Studio.

| Rol | Comandos |
| --- | --- |
| Tester | help, status, where y bug |
| Moderator | Comandos de Tester, issues, inspect, viewinventory, spectate, serverstats, history, warn y kick |
| Developer | Comandos de Tester, herramientas de juego, mundo, diagnóstico, assets y event solo en Studio |
| Admin | Herramientas de juego, mundo, diagnóstico, players, history, warn, kick, suspend y revoke |
| Owner | Todos los permisos de producción y asignación de roles en el servidor |
| Player | Sin acceso |

En producción, los usuarios sin asignación conservan el criterio de administración de Reports. En Studio, el rol de prueba Studio habilita todos los comandos si no se ha indicado otro rol. La lista de usuarios se entrega vacía.

Abrir con F4 o el botón OPS. Escribir help para ver la lista disponible. La salida se envía al usuario que hizo la consulta. No se admite código libre.

- `bug ai` registra la categoría, el jugador, la hora UTC, la posición y el evento. Las categorías son ai, combat, map, ui, legion e inventory. Se retienen los 30 últimos avisos de ese servidor en memoria.
- `issues` muestra los avisos. `server` resume población, eventos y energía. `assets` revisa las referencias configuradas del paquete.
- `weather Alpine Blizzard 60` y `weather storm` funcionan en servidores de juego. `event Patrol` sigue limitado a Studio. El clima admite de 15 a 300 segundos. Las regiones y los fenómenos están en Weather.lua.
- `history 123456` consulta el historial administrativo de un identificador de ejemplo. Para advertir, expulsar, suspender 24 horas o revocar se usa el comando, nombre exacto o ID y motivo Abuse, Cheating o Spam. Verificar el ID antes de escribir `confirm` en los siguientes 10 segundos. Otra orden cancela la confirmación pendiente. Las medidas respetan los controles de Reports y Community.

## Legiones

COMMS muestra los rangos, hitos y la bonificación de la legión. Las acciones de gestión usan el nombre exacto de un jugador conectado o un ID. Las invitaciones se envían en el mismo servidor y caducan a los 120 segundos. Al aceptarlas se vuelve a validar el rango de quien invitó.

| Rango | Permisos |
| --- | --- |
| Recruit | Nuevo ingreso. Participar, consultar actividad y salir |
| Member | Miembro confirmado. Rango predeterminado de los miembros anteriores |
| Officer | Invitar, expulsar a rangos inferiores y cambiar entre Recruit y Member |
| Founder | Gestionar todos los rangos inferiores y designar oficiales. Solo puede salir cuando queda solo |

El historial conserva 30 entradas UTC por legión. Se guarda con el registro de miembros, los rangos y el progreso. La defensa requiere que dos miembros obtengan crédito en la misma victoria de Town. La recuperación cuenta cada recogida de suministros de un incidente que el servidor haya entregado correctamente a un miembro.

Las misiones otorgan un 4 % adicional desde 15 de reputación, un 7 % desde 40 y un 10 % desde 75. Con al menos 15 se suman tres puntos porcentuales por tres defensas compartidas y dos por seis recuperaciones. El máximo es 15 %. El servidor calcula la bonificación sobre los Virions tras los potenciadores y redondea la parte adicional hacia abajo. Los hitos son permanentes mientras exista la legión. Bajar de 15 de reputación pausa el beneficio.

Para la HUD se replican LegionRank, LegionGoals, LegionBonus, LegionSupplies y LegionRep. Las operaciones de Community son LegionPromote, LegionDemote y LegionHistory. El historial se devuelve con LegionLog solo a quien lo solicita.

## Pruebas

Ejecutar tests/legion_console.lua y tests/community.lua durante Play en el servidor de Studio. Para probar la integración real entre sesiones se necesitan datos de prueba aislados con API Services habilitado. En Studio, Community utiliza memoria temporal incluso cuando las API están activas.

## Apariciones desde OPS

Abre OPS con F4 o su botón. Admin y Developer pueden usar las apariciones y los ajustes personales en el juego publicado y en Studio. El servidor registra el uso en su consola. El botín y las recompensas siguen las reglas normales de guardado. Los identificadores no llevan espacios y admiten mayúsculas y minúsculas.

### Ajustes personales

- `cap health 350` y `cap stamina 250` aceptan enteros de 100 a 1000. Conservan el porcentaje actual y nunca reducen el máximo natural del personaje.
- `resist damage 40` reduce el daño que pasa por Harm después de las defensas habituales. No cubre hambre, sed ni otros efectos directos de supervivencia.
- `resist radiation 50` reduce la dosis recibida del reactor. `resist heat 50` y `resist cold 50` ralentizan el alejamiento de la temperatura normal. Cada resistencia admite 0 a 95 por ciento.
- `vitals` consulta los ajustes. `vitals reset` los retira. Solo afectan al personaje del operador y se pierden al reaparecer.

### Catálogo y apariciones

| Comando | Resultado |
| --- | --- |
| `catalog weapons 2` | Busca por ID, nombre, categoría o rareza. Diez resultados por página. Usa `catalog all 1` para empezar. |
| `item AK47 max` | Entrega el arma al operador con el tier máximo admitido. Si omites el tier se usa T1. |
| `drop TacticalVest T2` | Deja un objeto recogible delante del personaje. |
| `item RedDot` | Conserva la rareza fija del accesorio. |
| `item Bandage max 3` | Entrega tres unidades. El límite es una pila y se informa si faltó espacio. |
| `mob list` | Lista las variantes de infectados y los roles humanos. |
| `mob Mutant 3` | Invoca de uno a seis personajes fuera de la zona segura, según el espacio disponible. Mutant es una variante experimental exclusiva de OPS. |
| `boss Juggernaut` | Invoca un único Juggernaut en Airfield, también de día. |
| `boss Sandworm` | Activa el encuentro en Pyramid. Permite repetirlo tras una baja y respeta el ataque en curso. |
| `airdrop` | Lanza suministros a 120–260 studs del operador. El descenso tarda 40 segundos y no consume el turno de la torre. |

Los grupos de OPS y el Juggernaut de prueba comparten un límite de 24 modelos por servidor y duran como máximo cinco minutos. Los infectados respetan también la reserva de población de la horda. Los airdrops de prueba se lanzan de uno en uno. El botín, los ataques y las recompensas funcionan durante la sesión.

Ejecuta `tests/ops_spawn.lua` en el servidor de Play para verificar roles, catálogo y cantidades.

## Guía de operaciones

### Acceso y registro

- `role Nombre Developer` cambia el rol de una persona conectada solo en este servidor. Admite Admin, Developer, Moderator, Tester y Player. No se puede conceder Owner desde la consola ni cambiar a una persona de servicio. Owner corresponde al propietario individual, al rango 255 del grupo propietario o a una asignación explícita en StaffRoles. Para roles permanentes configura los UserId en ese archivo.
- `duty on` identifica al operador sobre su personaje. Las ventajas personales, las herramientas de mundo y las de visualización activan el servicio automáticamente. Se pausan XP de nivel y clase, estadísticas competitivas, avances de misiones, aportaciones de salvamento y defensa de legión hasta reaparecer. Se conserva la economía habitual, las penalizaciones y el guardado de objetos. El distintivo se oculta durante la invisibilidad.
- `commandlogs 1` muestra las últimas órdenes de operación de este servidor en UTC. Retiene hasta 150 entradas en memoria. Registra intentos, no acredita el resultado. El historial de sanciones sigue separado.
- Usa Tab o pulsa una sugerencia para completar el texto. Las flechas arriba y abajo recorren las últimas 40 órdenes locales. El botón Catalog busca por identificador o nombre. Al escribir `item AK47 ` aparecen las opciones de tier.

### Personaje y equipo

| Comandos | Comportamiento |
| --- | --- |
| `god on`, `god off`, `heal`, `restore` | Protección de daño, curación o reposición de vida, estamina y necesidades. |
| `infect 50`, `mutation 5 1231`, `cure` | Infección de 0 a 100, mutación de 1 a 5 y tratamiento. El camino de mutación usa las ramas 1–3. Si se omite, conserva las elecciones posibles y completa los pasos anteriores con la rama 1. Cambia el estado de supervivencia real. |
| `speed 30`, `damage 2` | Velocidad en studs por segundo y multiplicador de daño. Ambos aceptan reset. |
| `infinite stamina`, `weight infinite`, `ammo infinite`, `reload instant` | Estamina sin gasto, supresión de penalizaciones por carga, disparos sin gastar el cargador y recarga sin espera. Se desactivan con off. Los huecos, el cargador inicial y los requisitos de recarga siguen vigentes. |
| `repair all`, `durability off` | Restaura el equipo dañado que llevas o suspende el desgaste. Usa durability on para reanudarlo. |
| `kit blackops`, `kit medic`, `kit survivor` | Entrega el equipo que cabe en el inventario. |
| `clearinventory` y después `confirm` | Elimina de forma permanente el contenido que llevas, incluida la ropa equipada. La bóveda queda intacta. Caduca a los 10 segundos o con otra orden. |

### Movimiento y diagnóstico

- `tp DeadCity`, `tp Town` y `tp Airfield` buscan suelo en la zona. `setpoint base` guarda la posición para `tp base`. `return` vuelve al punto anterior. `goto Nombre` y `bring Nombre` acercan un personaje al otro.
- `fly` usa el movimiento normal, Espacio para subir y Ctrl izquierdo o Q para bajar. `noclip on` activa también el vuelo para evitar caídas. `fly off` desactiva ambos. `invisible` oculta el avatar y lo quita de la selección de objetivos de los NPC.
- `spectate Nombre` sigue a otro jugador y `spectate off` vuelve al propio. `inspect Nombre` consulta sus estadísticas y `viewinventory Nombre` enumera lo que lleva.
- `hitboxes`, `showzones`, `showspawns` y `aidebug` alternan diagnósticos locales de colisiones, contornos, aparición y objetivos. Las zonas indican límites de modelos cargados y zonas seguras. Las marcas de NPC indican el origen de los actores activos cercanos. `serverstats` consulta jugadores, memoria, física y población.

### Mundo

- `time 22` admite las horas enteras de 0 a 23. `freezetime on` y `freezetime off` detienen y reanudan el reloj. `bloodmoon` lleva el calendario a las 20 h de una luna de sangre.
- `horde Town 50` distribuye el total solicitado entre tres oleadas. Admite de 3 a 60, requiere defensores, sin otra horda ni luna de sangre activa. Las reglas normales de espacio y población permanecen.
- `blackout on` apaga los circuitos de las instalaciones. `blackout off` permite que vuelvan los que aún tengan combustible.
- `clear mobs 100` retira infectados comunes y NPC temporales de OPS en un radio de 1 a 300 studs. Conserva a los jefes, los atacantes de la horda y el personal permanente.
- `resetloot` reactiva contenedores permanentes vacíos. Excluye los objetos caídos y las cajas temporales. Tiempo de espera de 60 segundos por operador.

## Menú visual

F4 y el botón OPS abren el panel. Las categorías se generan a partir de los comandos autorizados por el servidor. En pantallas estrechas, toca una acción para ver el formulario y vuelve con Actions. En pantallas bajas, el selector ocupa el panel completo.

- Selecciona una categoría y una acción. Usa los botones de opción, los selectores y los controles de cantidad. El texto verde muestra la orden que se enviará.
- Pin guarda el acceso a una acción durante la sesión. Recent muestra las últimas acciones. Los parámetros se vuelven a seleccionar para cada orden.
- Inventory permite filtrar por categoría, buscar por nombre o ID y seleccionar el tier y la cantidad. La vista previa utiliza el modelo o la imagen disponible en el juego.
- Los selectores de jugador muestran usuarios conectados. Para usuarios desconectados, History y Revoke admiten un ID numérico.
- Para acciones sensibles, comprueba el resumen antes de confirmar. Cancel descarta la confirmación. La bóveda no se borra con Clear inventory.
- Console abre la vista de texto. Menu vuelve a los botones. F4 cierra cualquiera de las dos vistas.

La prueba de cliente `tests/ops_menu.lua` compara los formularios con la respuesta inicial a help durante Play.
