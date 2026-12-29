# Visionary | Pruebas de campo

## Objetivo

Validar las funciones nuevas antes de abrir la Alpha. Los modelos de las instalaciones de campo y del Sandworm son provisionales. No se ha definido el desenlace de HELIOS ni un efecto de lanzamiento de misiles.

## Recorrido de acceso

| Nivel | Lugar de emisión | Coste provisional | Permite |
| --- | --- | --- | --- |
| L1 | RadioTower | 25 Virions | Pedir un airdrop con dos baterías |
| L2 | Airfield | 55 | Entrar al módulo de Airfield |
| L3 | Interior de Airfield | 100 | Entrar al bunker militar |
| L4 | Pasillo del bunker | 150 | Autorización de la consola de misiles |
| L5 | Interior del bunker | 250 | Autorización HELIOS |

Las tarjetas son credenciales digitales del perfil y se compran en orden. Cada red tiene un generador independiente. Un Gas Can lo alimenta durante 15 minutos. Los accesos de salida permanecen disponibles sin energía. Las autorizaciones L4 y L5 duran 60 segundos. No disparan eventos de historia. La Car Key sirve para recuperar combustible en accidentes.

Comprar los suministros en Town. Revisar la carga máxima antes de transportar combustible. Para reparar, acercarse al puesto junto a SafeSpawn o al exterior del bunker con un Scrap Metal. Se repara primero el objeto sostenido y luego una prenda equipada por uso.

## Grupos y moderación

En COMMS se escribe el nombre exacto del usuario o su identificador. El escuadrón admite seis miembros en el mismo servidor. Su líder puede activar el fuego amigo, inicialmente apagado. Un indicador verde identifica al escuadrón. El ámbar identifica a otros miembros de una legión. La legión por si sola no impide el daño.

Las legiones admiten 24 miembros. La invitación inicial se hace en el mismo servidor. El perfil conserva el identificador del fundador. El registro compartido Community_v1 se actualiza mediante UpdateAsync. El cliente puede solicitar una lectura y el servidor revalida la pertenencia cada 90 segundos. El líder puede quitar miembros por identificador aunque esten desconectados. Debe vaciar la legión antes de abandonarla.

El panel administrativo hereda los permisos de Reports. En Studio hay permisos de prueba y almacenamiento de moderación temporal. Las acciones sobre otros administradores están bloqueadas. El historial conserva las últimas 30 entradas por usuario. Advertencia, expulsión, suspensión de 24 horas y revocación requieren doble confirmación. Revisar los permisos del grupo, retención y borrado de datos antes de publicar. Si falla la lectura de moderación al entrar se registra un aviso y no se expulsa al jugador.

## Facciones y eventos

Las donaciones dan 5 puntos de reputación. Los impactos quitan 15. A partir de 20 los aliados pueden entregar suministros de su especialidad cada 30 minutos por rol al recibir una donación. Los puestos de ayuda permiten recuperar reputación sin abordar un guardia hostil. El puesto militar está junto al acceso exterior y el de Visionaries al borde del campamento.

Cada 7 a 13 minutos puede haber un incidente de cuatro minutos. El convoy, el accidente y los suministros usan el sector de pista de Airfield. La patrulla usa el campamento del bosque. COMMS muestra el evento activo. Las posiciones actuales dependen del mapa de town.

El Juggernaut aparece en Airfield durante la noche. El Sandworm surge en Pyramid tras el aviso en el suelo. La dosis del reactor decrece hasta cero en un radio horizontal de 130 studs y se recorta al límite de PowerPlant. Fuera de la zona, la dosis acumulada desciende y no aplica daño ni penalizacion de resistencia. La lluvia conserva su aspecto visual.

## Antes de publicar

- Ejecutar tests/frontier.lua y tests/community.lua en el servidor de Studio durante Play, ademas de las pruebas anteriores.
- Probar dos cuentas y dos servidores privados con datos de prueba independientes. Verificar reingreso, legiones, revocaciones y fuego amigo. No usar sanciones reales para probar.
- Revisar los puntos de control al mover edificios y comprobar las rutas de los NPC, rendimiento y controles tactiles.
- El validador de movimiento corrige desplazamientos anormales. No impone sanciones automáticas. Todo traslado autorizado debe llamar a Guard.Reset antes de mover al jugador.
- El audio 203785492 genero una petición como textura. La referencia de origen sigue pendiente de identificar.
