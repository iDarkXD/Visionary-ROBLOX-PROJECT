# Subir el mapa de Visionary a Roblox

Son 420 archivos: 229 modelos y 191 imágenes (789 MB). Todo se sube al grupo 8078665. Otras 529 imágenes ya estaban subidas y se usan por su id.

**Lo que falta ahora: 39 archivos (168 MB).** Son los dos arreglos de la central y del búnker, y los cuatro lugares nuevos: campamento, cantera con su mina, coliseo y torre de radio. Los 381 de antes no se vuelven a mandar.

Esta carpeta no toca la herramienta anterior. No la borres ni la muevas a medias: aquí se apunta lo que ya se ha subido (`subido_mapa_grupo_8078665.jsonl`).

## 1. La clave

1. Entra en https://create.roblox.com/dashboard/credentials, elige arriba a la izquierda el grupo 8078665 y crea una clave de API.
2. Añade el sistema **Assets API** con permisos **Read** y **Write**.
3. En las direcciones IP, pon la de tu PC y, si puedes, una fecha de caducidad cercana.
4. Pégala en la ventana. No se guarda en ningún archivo, así que hay que pegarla cada vez que la abras. No la mandes por el chat.

## 2. La muestra

1. Abre `Subir el mapa.bat` y pulsa **1. Subir una muestra**: 13 archivos, unos 37 MB. Son los dos arreglos, el campamento entero y algo de la cantera, del coliseo y de la torre. Cada uno se comprueba unos 3 minutos después de subirlo.
2. Pulsa **3. Preparar Studio**. Cierra Studio, vuelve a abrirlo y abre un **lugar de prueba del grupo**, no el juego real.
3. En Plugins > Visionary > **Montar el mapa**, elige los lotes y pulsa **Traer de Roblox lo elegido** y luego **Ponerlo a la vista**. Todo queda en `Workspace.VisionaryFilas`, muy por encima del suelo: selecciónala y pulsa F. Las piezas, las casas y las criaturas salen en filas; la base, la central, el búnker y los cuatro lugares nuevos salen enteros. Aparte quedan las rocas y los árboles del búnker, que en el juego se apoyan en la montaña, y el satélite.

Mira que nada esté tumbado, deformado ni con un tamaño raro, y que se vean las texturas.

**Montarlo aquí** en el lugar de prueba: como ahí no está el mapa del juego, lo monta entero alrededor del centro para recorrerlo con Play. La base queda al norte, la central al este, el búnker y las filas con lo pequeño al oeste, y al sur, de oeste a este, el campamento, la cantera, el coliseo y la torre de radio. No mueve nada de lo que ya tengas. Las puertas y los ascensores del búnker, y la montaña que lo cubre, son del juego real: ahí sus puertas se atraviesan. **Quitarlo todo y dejarlo como estaba** borra los lotes elegidos y lo puesto a la vista.

En la ventana Output pueden salir avisos rojos de `ContentId ... failed`. Son de Studio, mientras prepara las imágenes. Si la textura se ve, no importan. Los que cuentan son los que empiezan por `Visionary:`.

Si un cuadro de material o una pieza se queda lisa, casi blanca, es que Studio no pudo preparar su textura porque pidió muchas a la vez. Espera unos minutos, elige lo que se ve liso y pulsa **Reintentar las texturas lisas** en el plugin. El plugin le cambia un poco el tono de metal, para que Studio prepare una textura nueva; casi no se nota. No hay que volver a subir nada.

Con la muestra solo se pueden montar enteros el campamento, la central y el búnker. De la cantera, el coliseo y la torre hay unas pocas piezas: míralas con **Ponerlo a la vista**. Diez materiales salen de la biblioteca del juego (los que empiezan por `NV_`): en un lugar de prueba vacío se ve su material básico.

En la cantera de prueba, acércate a un derrumbe y mantén E: pasa de entero a medio picar y a abierto. En el coliseo, E sube los rastrillos y abre las puertas. Es solo para poder recorrerlos: el código de picar, el de los duelos y el de las alarmas es del juego y todavía no está.

Si se ve bien, pulsa **La muestra se ve bien**. Hasta entonces la ventana no deja subir el resto.

## 3. El resto

Marca los lotes y pulsa **2. Subir lo marcado**. Puedes ir de uno en uno. Deja **Colores y variantes (al final)** para el final: ahí van los colores de las mutaciones y el resto de las superficies del pueblo.

Puedes pulsar **Parar** o cerrar la ventana cuando quieras: al volver sigue donde estaba, sin repetir. Empieza a un archivo cada 4 segundos y acelera poco a poco. Si Roblox pide esperar, espera y sigue sola.

Si se corta internet justo mientras se envía un archivo, ese archivo podría quedar subido dos veces. No afecta al mapa.

## Si Roblox modera algo

La ventana para toda la subida y dice qué archivo es. Ese archivo no se vuelve a mandar igual.

1. Mira el aviso en roblox.com y pásale el nombre a Claude, para corregirlo y buscar otros parecidos.
2. Cuando el aviso o la apelación estén resueltos, pulsa **Ya resolví el aviso**.

Si un archivo falla con "Unknown Error", la ventana lo aparta y lo reintenta al final, solo y con un nombre neutro.

## Cuando hay un arreglo

Lo que cambia de forma va en un archivo nuevo, y los demás se quedan como están. La ventana solo marca como pendiente ese archivo. Súbelo con **2. Subir lo marcado**, pulsa **3. Preparar Studio** y reinicia Studio.

- `central/Arreglos_1.fbx`: el pasillo al reactor 1, la salida del mirador y los ventanales rotos.
- `bunker/Bunker_22.fbx`: el muro recortado y el marco de la puerta blindada de la escalera del reactor.

## 4. Montarlo en el juego

1. **Guarda una copia del juego** (Archivo > Guardar en archivo como).
2. Pulsa otra vez **3. Preparar Studio**, para que el plugin tenga todo lo subido, y reinicia Studio.
3. Abre el juego, elige un lote, tráelo y pulsa **Montarlo aquí**. Solo crea los materiales que usa el mapa.
4. Espera un par de minutos y mira si algún material quedó liso. Si pasa, elígelo y pulsa **Reintentar las texturas lisas**. Revísalo todo antes de guardar y publicar. **Quitarlo todo y dejarlo como estaba** deshace el montaje.

Un lote solo se puede montar en el juego cuando está subido entero.

El campamento, la cantera, el coliseo y la torre todavía no se pueden montar en el juego real: antes hay que preparar su terreno en el mapa. Si lo intentas, el plugin lo dice y no toca nada.
