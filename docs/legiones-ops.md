# Legiones y consola de operaciones

## Roles del equipo

El servidor consulta `src/server/StaffRoles.lua`. Cada entrada usa el UserId numérico de Roblox y un único rol. Los nombres visibles no otorgan permisos. Una asignación explícita prevalece sobre los permisos anteriores, también en Studio.

| Rol | Comandos |
| --- | --- |
| Tester | help, status, where y bug |
| Developer | Los anteriores, issues, server y assets. weather y event solo en Studio |
| Admin | Comandos de Tester, issues, server, players, history, warn, kick, suspend y revoke |
| Player | Sin acceso |

En producción, los usuarios sin asignación conservan el criterio de administración de Reports. En Studio, el rol de prueba Studio habilita todos los comandos si no se ha indicado otro rol. La lista de usuarios se entrega vacía.

Abrir con F4 o el botón OPS. Escribir help para ver la lista disponible. La salida se envía al usuario que hizo la consulta. No se admite código libre.

- `bug ai` registra la categoría, el jugador, la hora UTC, la posición y el evento. Las categorías son ai, combat, map, ui, legion e inventory. Se retienen los 30 últimos avisos de ese servidor en memoria.
- `issues` muestra los avisos. `server` resume población, eventos y energía. `assets` revisa las referencias configuradas del paquete.
- `weather Alpine Blizzard 60` y `event Patrol` sirven para pruebas locales. El clima admite de 15 a 300 segundos. Las regiones y los fenómenos están en Weather.lua.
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
