# Revisión lógica de la base militar

**Los 20 puntos están corregidos desde el 25 de diciembre de 2026.** Lo que se hizo está al final, en «Cómo quedó». Las tablas describen la base como estaba antes.

Revisión hecha el mismo día sobre la versión dañada (3e52093). Las medidas están en studs, con el centro de la base en (0, 0). Los números de las imágenes de `Revision_base_militar.jpg` son los de esta lista.

Tamaño del arreglo: **pequeño** (mover o quitar piezas), **mediano** (añadir una instalación o rehacer parte de una sala), **grande** (un edificio o un cambio de planta).

## Rompe la lógica

| Nº | Dónde | Qué pasa | Medida | Arreglo propuesto | Tamaño |
|---|---|---|---|---|---|
| 1 | Edificio principal, salida a la azotea | La baranda cruza toda la llegada de la escalera. No se puede salir a la azotea, y es el único acceso. También pasa sin los daños. | Baranda de 8,0 delante de un tramo de unos 6,8 | Girar la baranda para que proteja el hueco y deje libre la llegada | Pequeño |
| 2 | Torre de control, cabina | Se sube hasta arriba, pero los puestos con sus sillas y la baranda encierran la llegada. No se alcanza el resto de la cabina ni el balcón. | Una persona de 2,4 de ancho no pasa por ningún lado; una de 1,2 tampoco | Correr los puestos del oeste y acortar la baranda | Pequeño |
| 3 | Portón de aviones | Cerrado, queda un hueco entre el final de la hoja norte y la torre. Se entra a pie aunque los dos portones estén cerrados desde el piso 4. | 3,7 de ancho, en (-580, 405) | Alargar la hoja o poner un tope de hormigón | Pequeño |
| 4 | Toda la base | No hay ningún inodoro. Los barracks no tienen baño ni agua. | 72 camas; 6 duchas y 4 muebles de lavabos, todos en el edificio principal | Baños junto a los lockers y en el piso 2, y un bloque de baños entre los barracks | Mediano |
| 5 | Toda la base | No hay cocina ni comedor. | 0 | Un comedor con cocina cerca de los barracks | Grande |
| 6 | Edificio principal | No hay ascensor ni montacargas. La enfermería y la armería están en el piso 2, y los quirófanos en el subsuelo. | Tramos de unos 6,8 de ancho; una cama mide 3,8 x 8,1 y un soporte de misiles 11,3 x 4,4 | Un montacargas entre los pisos 1 y 4, averiado por la explosión | Grande |
| 7 | Subsuelo | La compuerta es la única entrada y salida de las diez salas. Hay palanca de emergencia por dentro, pero si se bloquea la compuerta nadie sale. | 1 acceso | Escalera de emergencia que solo se abra desde dentro. Cambia tu idea del acceso único, así que lo decides tú | Mediano |
| 8 | Pisos 1 a 4 | El campo de tiro, las 4 salas del piso 2, las 6 del piso 3 y las 5 del piso 4 tienen una sola puerta. | 16 salas; la enfermería mide 110 x 57 | Segunda puerta en las grandes: enfermería, armería, taller, bodega y sala de comando | Mediano |
| 9 | Central eléctrica | Los generadores no tienen tanque de diésel ni tubería. | 4 generadores; el depósito de combustible está a unos 420 | Un tanque con su cubeto y tuberías a los cuatro | Pequeño |
| 10 | Central eléctrica | Los cables llegan a la reja de los transformadores y ahí terminan. Nada sale hacia los edificios. | Terminan en (222, 76) | Conectar los transformadores y sacar una canaleta enterrada con tapas hasta el edificio principal y los hangares | Mediano |
| 11 | Campo de tiro | No tiene extracción de humo ni de plomo. | Sala de 124 x 57, sin ningún ducto | Ductos en el techo con salida por el muro oeste | Pequeño |

## Se nota

| Nº | Dónde | Qué pasa | Medida | Arreglo propuesto | Tamaño |
|---|---|---|---|---|---|
| 12 | Extintores | Faltan donde más hacen falta. | 37 en total: 1 en todo el piso 2, y ninguno en el piso 3, la torre de control ni la central eléctrica | Añadir entre 10 y 12 | Pequeño |
| 13 | Piso 3, mapa estratégico | La pantalla grande está montada sobre dos ventanas. | Tapa el 80 % de una y el 78 % de la otra | Cerrar esas dos ventanas o pasar la pantalla a otra pared | Pequeño |
| 14 | Daños | Quedaron piezas sueltas en el aire: varillas del muro y de la fachada, partes de la antena rota, manchas y grietas sobre pared que ya no existe. | 39 varillas en la muralla (hasta 1,63), 15 en la fachada (hasta 2,19), 8 piezas en la azotea (hasta 6,02), 5 manchas y grietas (hasta 4,65) | Unirlas o quitarlas | Pequeño |
| 15 | Muebles, torres y vehículos | Partes separadas de su propio objeto, también sin daños: cascos, apoyabrazos de quirófano, faros, un aro de acero en 14 torres y dos nidos de ametralladora. | 17 cascos a 0,31; 4 mesas a 0,14; 14 torres a 0,40; 19 partes de vehículos entre 0,11 y 0,64; 2 nidos a 0,17 | Acercarlas en el modelo de cada objeto | Pequeño |
| 16 | Edificio principal | No hay muelle de carga para la bodega. | 0 accesos para camión | Muelle con portón enrollable, junto al montacargas del punto 6 | Mediano |
| 17 | Letreros de las calles | Los cinco postes de los cruces solo se leen viniendo del sur. Quien entra por el portón de aviones ve el reverso. Además, «HANGARS >» apunta al este, y los hangares de aviones están al oeste. | 5 postes | Letrero por las dos caras y separar «AIRCRAFT» de «TANKS / HELICOPTERS» | Pequeño |

## Detalles

| Nº | Dónde | Qué pasa | Medida | Arreglo propuesto | Tamaño |
|---|---|---|---|---|---|
| 18 | Ventanas | Banderas delante de cuatro ventanas del piso 3. En el piso 2, tres tornos, un tanque de oxígeno y una cortina asoman por la parte baja, y en el piso 3 una planta. | Las banderas tapan del 12 al 20 %; un torno mide 5,0 y la ventana empieza a 4,2 | Correrlos al tramo de pared | Pequeño |
| 19 | Garita de la entrada | El letrero STOP cuelga solo de la esquina del techo. | Se apoya en 0,5 de sus 5,0 de ancho | Ponerle un poste | Pequeño |
| 20 | Zona del Juggernaut | Una barrera está metida dentro de unos sacos. | 0,53, en (55, 66) | Separarlos | Pequeño |

## Lo que sí funciona

- Con la compuerta abierta se llega caminando a todas las salas de los 4 pisos y del subsuelo. Con la compuerta cerrada no se entra al subsuelo por ningún boquete.
- Los daños no abrieron ninguna entrada nueva en la muralla.
- Los vehículos llegan a todos los sitios: el paso más estrecho es de 17,9 y el vehículo más ancho mide 16,6.
- Los aviones salen de sus hangares y llegan a la pista (paso mínimo de 36,9 para 30,8 de ala). Los helicópteros (rotor de 39,8, paso de 48,4) y los tanques también salen.
- Alrededor del helipuerto hay 62 libres y el rotor alcanza unos 20.
- La zona del Juggernaut tiene cobertura: en promedio a 9,8, y como mucho a 25,5 desde el centro.
- Los generadores tienen sus escapes. Los barracks tienen dos puertas y dos extintores cada uno.

## Cómo se midió y qué falta

Se recorrió con una persona de 5,4 de alto y 2,4 de ancho, contando las barandas finas como sólidas. Lo que flota se midió con la forma real de cada pieza: 123 grupos sueltos, y 65 en la versión sin daños. El tanque de oxígeno, los tornos, la cortina, la planta y la barrera de los puntos 18 y 20 los midió el hilo de la central nuclear.

No se probó en Roblox Studio, no se comprobó la subida por las escaleras de mano de las torres, y los pasos de vehículos se midieron en plano, sin simular los giros.

## Cómo quedó

| Nº | Arreglo |
|---|---|
| 1 | La baranda protege el hueco y la llegada a la azotea queda libre. |
| 2 | La torre tiene tres puestos en vez de cuatro. Se sale de la escalera a la cabina y se da la vuelta completa al balcón, cuyas esquinas además no tenían suelo firme. |
| 3 | Un bloque de hormigón cierra el extremo norte del portón de aviones. |
| 4 | Baños junto a los lockers, en la enfermería y en la sala de sargentos, y dos bloques de baños y duchas al sur de los barracks. |
| 5 | Comedor con 12 mesas, cocina, mostrador de servicio y despensa, al sur de los barracks. |
| 6 | Montacargas del piso 1 al 4, averiado y parado en el piso 1. |
| 7 | Escalera de emergencia en el extremo oeste del subsuelo. Su puerta solo se abre desde dentro: la compuerta sigue siendo la única entrada. |
| 8 | Segunda puerta en el campo de tiro y en las salas grandes de los pisos 2, 3 y 4. |
| 9 | Tanque de diésel con su cubeto y tubería a los cuatro generadores. |
| 10 | Los cables llegan a los transformadores y salen por zanjas con tapa hasta todos los edificios. |
| 11 | Dos ductos con ventilador en el campo de tiro y salida por la fachada oeste. |
| 12 | Extintores en los pisos 2 y 3, la torre, la central eléctrica y los edificios nuevos. |
| 13 | Las dos ventanas de detrás de la pantalla están cerradas con acero. |
| 14, 15 | No queda ninguna pieza en el aire, ni con los daños ni sin ellos. |
| 16 | Muelle de carga con rampa, camión y persiana atascada, junto al montacargas. |
| 17 | Los postes de los cruces se leen por las dos caras y separan aviones, tanques y helicópteros. |
| 18 | Banderas, tornos, tanque de oxígeno, cortina y plantas están en los tramos de pared. |
| 19 | El letrero STOP tiene su propio poste. |
| 20 | La barrera y los sacos ya no se tocan. |

Se repitieron las mismas mediciones: con la compuerta abierta se llega a pie a todas las salas, con ella cerrada y la puerta de emergencia cerrada no se entra al subsuelo, y con los dos portones cerrados no se entra a la base. Sigue sin probarse en Roblox Studio.
