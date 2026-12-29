# Visionary | Pruebas de campo

## Objetivo

Validar las funciones nuevas antes de abrir la Alpha. Los modelos de las instalaciones de campo y del Sandworm son provisionales. No se ha definido el desenlace de HELIOS ni un efecto de lanzamiento de misiles.

## Recorrido de acceso

| Nivel | Lugar de emisión | Coste provisional | Permite |
| --- | --- | --- | --- |
| L1 | RadioTower | 25 Virions | Pedir un airdrop con dos baterías |
| L2 | Airfield | 55 | Entrar al módulo de Airfield |
| L3 | Interior de Airfield | 100 | Entrar al búnker militar |
| L4 | Pasillo del búnker | 150 | Autorización de la consola de misiles |
| L5 | Interior del búnker | 250 | Autorización HELIOS |
| L5.1 | Lector contiguo a HELIOS | Sin coste adicional | Sala Juggernaut Black-Ops |

Las tarjetas son credenciales digitales del perfil y se compran en orden. Cada red tiene un generador independiente. Un Gas Can lo alimenta durante 15 minutos. Los accesos de salida permanecen disponibles sin energía. Las autorizaciones L4 y L5 duran 60 segundos. No disparan eventos de historia. La Car Key sirve para recuperar combustible en accidentes.

Validar L5 en HELIOS con energía y usar el lector L5.1 en los siguientes 60 segundos. La credencial L5.1 queda en el perfil. La sala requiere energía para entrar y permite salir incluso durante un apagón. El soporte ArmorMount reserva la clave JuggernautBlackOps para el nuevo paquete. No entrega la armadura.

Comprar los suministros en Town. Revisar la carga máxima antes de transportar combustible. Para reparar, acercarse al puesto junto a SafeSpawn o al exterior del búnker con un Scrap Metal. Se repara primero el objeto sostenido y luego una prenda equipada por uso.

## Grupos y moderación

En COMMS se escribe el nombre exacto del usuario o su identificador. El escuadrón admite seis miembros en el mismo servidor. Su líder puede activar el fuego amigo, inicialmente apagado. Un indicador verde identifica al escuadrón. El ámbar identifica a otros miembros de una legión. La legión por sí sola no impide el daño.

Las legiones admiten 24 miembros. La invitación inicial se hace en el mismo servidor. El perfil conserva el identificador del fundador. El registro compartido Community_v1 se actualiza mediante UpdateAsync. El cliente puede solicitar una lectura y el servidor revalida la pertenencia cada 90 segundos. El líder puede quitar miembros por identificador aunque estén desconectados. Debe vaciar la legión antes de abandonarla.

El panel administrativo hereda los permisos de Reports. En Studio hay permisos de prueba y almacenamiento de moderación temporal. Las acciones sobre otros administradores están bloqueadas. El historial conserva las últimas 30 entradas por usuario. Advertencia, expulsión, suspensión de 24 horas y revocación requieren doble confirmación. Revisar los permisos del grupo, retención y borrado de datos antes de publicar. Si falla la lectura de moderación al entrar se registra un aviso y no se expulsa al jugador.

## Facciones y eventos

La reputación compartida va de −100 a +100. Cada victoria en Town aporta 5 puntos al escuadrón y a la legión que tengan al menos dos participantes con crédito. Cada grupo recibe los puntos una sola vez por defensa. Matar a un compañero resta 15 puntos a cada grupo que compartan. La reputación del escuadrón termina al disolverlo. La legión guarda la suya con su registro global. Los campos antiguos de facción no se convierten en reputación de grupo.

La HUD puede leer los atributos SquadRep y LegionRep en el jugador. Un valor ausente indica que el jugador no pertenece a ese grupo. Clearance puede valer 5.1. Los NPC publican Activity y Stock.

Los militares advierten durante seis segundos antes de atacar al intruso que permanezca en el perímetro sin L3. Atacar a un NPC genera una alerta de dos minutos por jugador y facción. Los guardias comunican la última posición observada y buscan cobertura si están heridos. Los civiles se refugian, los médicos atienden a los heridos y el personal repone suministros durante su jornada. El intercambio tiene un límite por jugador y rol de 30 minutos.

Cada 7 a 13 minutos puede haber un incidente de cuatro minutos. El convoy, el accidente y los suministros usan el sector de pista de Airfield. La patrulla usa el campamento del bosque. COMMS muestra el evento activo. Las posiciones actuales dependen del mapa de town.

El Juggernaut aparece en Airfield durante la noche. El Sandworm surge en Pyramid tras el aviso en el suelo. La dosis del reactor decrece hasta cero en un radio horizontal de 130 studs y se recorta al límite de PowerPlant. Fuera de la zona, la dosis acumulada desciende y no aplica daño ni penalización de resistencia. La lluvia conserva su aspecto visual.

## Antes de publicar

- Ejecutar tests/frontier.lua y tests/community.lua en el servidor de Studio durante Play, además de las pruebas anteriores.
- Probar varios clientes locales en Studio. Para la persistencia, usar sesiones independientes de prueba en una experiencia separada con datos aislados. Verificar reingreso, legiones, revocaciones y fuego amigo. No usar sanciones reales para probar.
- Revisar los puntos de control al mover edificios y comprobar las rutas de los NPC, rendimiento y controles táctiles.
- El validador de movimiento corrige desplazamientos anormales. No impone sanciones automáticas. Todo traslado autorizado debe llamar a Guard.Reset antes de mover al jugador.
- Rojo 7.7.1 incluye el sonido de notificación 203785492 en la lista de precarga de imágenes. El [parche opcional](rojo-7.7.1-preload.patch) se aplica al archivo fuente preloadAssets.lua desde su directorio. Omite Assets.Sounds durante la precarga y conserva la reproducción bajo demanda. Se verificó sobre una copia temporal. No se modificó el complemento instalado.
