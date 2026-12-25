# Revisión de la lógica de la central nuclear

Medido en el modelo de Blender (1 unidad = 1 stud). No se ha probado en Roblox Studio.
Las filas con ✅ ya están corregidas (la columna «Qué pasa» cuenta cómo estaban). Las fotos de antes y después están en `pictures/arreglos/`, con los mismos números.
Las medidas de paso salen de un recorrido calculado a pie, sin saltar.

Tamaño del arreglo: **pequeño** (mover, quitar o girar algo), **mediano** (piezas nuevas en un sitio), **grande** (un edificio o varios pisos).

## Rompe la lógica

| Nº | Dónde | Qué pasa | Medida | Arreglo propuesto | Tamaño |
|---|---|---|---|---|---|
| ✅ 1 | Zona médica, escalera al piso 2; edificio principal, escalera oeste al piso 5 | Una baranda cierra todo el ancho de la llegada. El piso 2 médico no se alcanza caminando (6 muebles con botín, aislamiento, laboratorio). Al piso 5 solo se llega por la escalera este | Baranda de 3.6 de alto y 15 de ancho | Quitar ese tramo de baranda en las dos escaleras | Pequeño |
| 2 | Edificio principal y zona médica | No hay ascensor ni montacargas de obra. En el piso 4 hay un montacargas, 7 cascos de combustible y barriles; en el piso 2 médico, camillas | Escaleras de 6.8 de ancho; cascos de 6.4 × 5.6; camilla de 8 de largo con descanso de 7.5 | Un ascensor de carga del muelle a la azotea y uno de camillas en la zona médica (pueden estar averiados) | Grande |
| 3 | Nave de turbinas del reactor 2 (nº 7 del plano) | Está en el plano, pero solo hay piso y escombros; no se entiende que allí hubo un edificio | Sitio de 90 × 240; lo más alto mide 4.2 | Construir la ruina: columnas rotas, paredes a medias, una turbina volcada y tuberías cortadas | Grande |
| ✅ 4 | Entre la sala de turbinas y la subestación | Nada lleva la electricidad a los transformadores | 194 studs sin un solo cable | Ductos de barras o torres con cables, pasando por encima del taller | Mediano |
| ✅ 5 | Generadores diésel del piso 3 y chimeneas de la azotea | Los escapes terminan en el techo del piso 3; las chimeneas de la azotea no conectan con nada | 87 a 115 studs de distancia; nada en los pisos 4 y 5 | Subir los escapes por la fachada norte y poner allí las chimeneas | Mediano |
| ✅ 6 | Toda la planta | Los únicos baños son los 5 de las celdas | 0 para empleados, con estacionamiento para unos 80 autos | Baños junto a los vestidores del piso 1, y en oficinas, zona médica y bomberos | Mediano |
| ✅ 7 | Reactor 1 y su torre de enfriamiento | No se ve ninguna tubería entre los dos. Podrían ir enterradas, pero nada lo indica | Ninguna a menos de 120 studs del centro de la torre | Dos tuberías grandes, o tapas y válvulas que muestren que van bajo tierra | Mediano |
| ✅ 8 | Control radiactivo | Está fuera de la cerca de exclusión y la carretera pasa de largo: nadie está obligado a entrar | A 30 studs de la cerca; ir hasta su puerta es un desvío de 102 | Cerrar la carretera y desviar el paso por dentro del control | Mediano |
| ✅ 9 | Puente del reactor 1 al piso 4 | Se pasa del reactor al edificio limpio sin dosimetría ni cambio de ropa | 0 arcos en los dos extremos (sí hay en las plantas bajas) | Un puesto con 2 arcos, banco y ropa sucia en la entrada al piso 4 | Pequeño |
| ✅ 10 | Muelle de carga | El camión no cabe para arrimar la cola: el taller queda enfrente | 18.3 studs libres; el camión mide 25.4 | Girar el muelle para que el camión se ponga de lado, o correr el taller al norte | Mediano |

## Se nota

| Nº | Dónde | Qué pasa | Medida | Arreglo propuesto | Tamaño |
|---|---|---|---|---|---|
| ✅ 11 | Entrada de servicio, al oeste | Hueco en la doble cerca sin portón, barrera ni garita | 40 studs | Portón corredizo, garita y barrera (puede estar embestido y abierto) | Mediano |
| ✅ 12 | Sala de turbinas, piso 3 | Sin grúa ni compuerta para sacar una máquina | Turbina de 85 × 14 × 13; puerta más ancha, 10; quedan 2 studs hasta el techo | Una compuerta grande en la fachada y rieles de grúa; por la altura, la grúa exige abrir el techo o ser muy plana | Mediano |
| ✅ 13 | Rejillas de ventilación | Por fuera hay rejillas y por dentro la pared es lisa | 47 en el piso 3, 5 en el reactor 1 y 8 en la azotea | Poner la misma rejilla por dentro | Pequeño |
| ✅ 14 | Control radiactivo, lado contaminado | El nido de sacos y las barreras tapan la entrada del lavado de vehículos | A 10 studs de la cortina; un camión no pasa | Mover el nido a un lado y abrir la línea de barreras | Pequeño |
| ✅ 15 | Sala de mando, dentro, junto a la puerta | El letrero "< REACTOR 1" apunta a la sala del reactor 2 | La sala correcta está a la derecha | Cambiar la flecha de lado | Pequeño |
| ✅ 16 | Salas de mando, piso 5 | Una sola salida para las dos salas; si se bloquea la puerta, el jugador queda encerrado | Una puerta de 9 studs | Segunda puerta hacia el pasillo o una salida de emergencia | Pequeño |
| ✅ 17 | Zona del jefe, frente al reactor 2 | Hay varias salidas anchas, pero nada donde cubrirse | 0 obstáculos en 70 studs a la redonda; los primeros, a 75-100 | De 6 a 8 coberturas: bloques caídos, un camión, barreras | Pequeño |
| ✅ 18 | Azotea y estación de bomberos | La puerta de la sala de máquinas da a un bloque macizo; la torre de mangueras también es maciza y sin escalera | 78 × 44 × 20 y 12 × 12 × 26 | Vaciar la sala de máquinas y ponerle equipos; escalera y puerta en la torre | Mediano |
| ✅ 19 | Agua del reactor 1 (sin foto: es algo que falta) | Existen "PUMP HOUSE 2" y "OUTFALL 2", pero no la casa de bombas 1 ni una toma de agua | 0 | Una casa de bombas 1 junto a los tanques o al canal | Mediano |

## Detalles

| Nº | Dónde | Qué pasa | Medida | Arreglo propuesto | Tamaño |
|---|---|---|---|---|---|
| ✅ 20 | Reactor 1 y zona médica (sin foto) | Muebles que tapan ventanas por dentro | Una tapada por completo y otra al 89 % en el reactor 1; dos cerca del 44 % | Correr esos tableros y estantes | Pequeño |
| ✅ 21 | Helipuerto | Las palas del helicóptero quedan muy cerca de la estación de bomberos | 5.8 studs; está 4 studs fuera del centro, hacia la pared | Centrarlo y alejar la plataforma unos 10 studs | Pequeño |
| ✅ 22 | Toda la planta (sin foto) | Casi no hay extintores | 4: reactor 1, piso 1 (2) y piso 3 | Uno por pasillo y por taller | Pequeño |
| ✅ 23 | Generadores (sin foto) | No hay tanque de diésel | Solo 5 barriles y 3 bidones | Un tanque con tubería a los tres motores | Pequeño |
| ✅ 24 | Reactor 1 (sin foto) | Desde la galería, el combustible nuevo solo puede bajar a la sala por escaleras | 34 studs de bajada, escaleras de 6 de ancho | Que lo baje una grúa, con una abertura en la galería | Mediano |

## Lo que sí funciona

- **A.** Descontaminación del piso 1: ropa sucia, duchas, ropa limpia y dosimetría, en ese orden. El lado sucio solo conecta con el limpio por las duchas.
- **B.** El vapor del reactor 1 cruza por el puente y llega a las turbinas; el agua vuelve por la otra tubería.
- **C.** El agua del reactor 2 va a la casa de bombas 2, de ahí al canal y al lago.
- **D.** Los daños miran a la explosión: ventanas rotas del lado de la explosión, 100 % en el reactor 1 y 79 % en el edificio principal; en los otros lados, entre 18 y 38 %. Los 8 postes inclinados caen en dirección contraria a la explosión, y menos cuanto más lejos.
- Las 111 puertas abren sin chocar con nada.
- Todo el botín se alcanza a pie (antes, salvo el del punto 1).
- Un vehículo de 11 de ancho llega desde la entrada principal a la subestación, los tanques, los talleres, los bomberos, la zona médica y el helipuerto. El camión de bomberos y la ambulancia caben por sus entradas.
- La cerca exterior está cerrada, salvo sus entradas y la brecha hecha a propósito.

## Corrección a un informe anterior

Antes dije que a pie se llegaba a todos los sitios previstos. Era falso en las dos escaleras del punto 1: `walk.py` pasa por alto los obstáculos muy delgados, como las barandas. **Ya está corregido:** `walk.py` toma todo obstáculo como si tuviera al menos 0.75 de ancho, y con eso las dos escaleras pasan. `drive.py` comprueba aparte las rutas de los vehículos y el espacio del jefe.
