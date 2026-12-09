# Informe de QA del mundo de prueba y la aparición

**Proyecto** — Visionary Roblox Project  
**Estado** — Compilación de Rojo y 33 comprobaciones de cámara aprobadas. Pruebas de juego en Studio pendientes.

## Cambios

- El servidor crea una zona segura central con un punto de aparición y una salida hacia el exterior. El patio exterior tiene coberturas y un puesto provisional. La parte invisible `Workspace.MenuCamera` encuadra ambas zonas desde el menú.
- El volumen etiquetado `SafeZone` se consulta en el servidor con `TestWorld.IsSafePosition(position)`. El límite es inclusivo. Los sistemas de combate podrán usar esa consulta para aplicar sus reglas.
- Los jugadores entran sin personaje. **Play Multiplayer** envía la solicitud al servidor y el menú sigue visible hasta que el cliente recibe un personaje listo. El servidor evita cargas simultáneas para un mismo jugador y programa su reaparición tras morir.
- Si la espera de Play supera 15 segundos, el botón permite volver a intentar. El mapa y su encuadre son provisionales. La reaparición usa `Players.RespawnTime`.

## Pruebas en Studio

1. Inicia una sesión con servidor y dos clientes. Antes de pulsar **Play** en cualquiera, confirma desde el servidor que ambos tienen `Character == nil`. El ratón y la rueda deberían dejar intacto el encuadre del menú.
2. Pulsa **Play** varias veces en el primer cliente. Confirma que obtiene un solo personaje en **SafeSpawn**, que el menú se cierra y que el segundo cliente sigue en el menú sin personaje.
3. Camina desde SafeSpawn hasta el exterior por la puerta. Comprueba en el servidor que `TestWorld.IsSafePosition` devuelve verdadero dentro y falso fuera. Como referencias reproducibles, usa `Vector3.new(0, 4, 0)`, `Vector3.new(32, 4, 0)` y `Vector3.new(33, 4, 0)`. Los dos primeros puntos están en la zona segura y el tercero queda fuera.
4. Restablece el personaje del primer cliente. Confirma que reaparece en SafeSpawn después de `Players.RespawnTime`, con movimiento y cámara disponibles, y que el menú de inicio sigue cerrado.
5. Pulsa **Play** en el segundo cliente y haz que ambos salgan al patio. Confirma que cada jugador conserva su propio personaje y que el límite de la zona es el mismo para ambos.
6. Ejecuta la [prueba de cámara y menú de la segunda ronda](informe_correccion_bugs_ronda2_para_gpt6.md#3-prueba-manual-pendiente-en-studio-antes-de-construir-encima), especialmente puntero, mando y retorno a primera persona después de Play.

Para Opus, registra el caso, el número de clientes, el resultado de cada uno y los errores de **Output**.
