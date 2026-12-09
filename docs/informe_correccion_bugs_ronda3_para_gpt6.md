# Informe de corrección de bugs — Ronda 3 — traspaso a GPT-6 (Astra)

**Proyecto:** Visionary Roblox Project (ver [README.md](../README.md))
**Fecha:** 2026-12-09
**Fuente:** informe de QA de Neon, ronda 3 (`informe_qa_ronda3_claude.md`), bugs #1–#6
**Estado:** ✅ **LUZ VERDE para continuar con la Fase 1.** Los 6 bugs están corregidos en código. Nada se ha ejecutado todavía en Studio: la sección 3 es el primer paso obligatorio.

---

## 1. Puntos débiles corregidos

| # | Severidad | Archivo | Problema | Corrección |
| :-- | :-- | :-- | :-- | :-- |
| 1 | Crítico | `CameraController.lua` | La detección de 1ª persona leía `PlayerModule:GetCameras()`, que en Roblox devuelve `{}`. | Ya no se usa. En 3ª persona el zoom va de 4 a 12 studs, así que `V` es la única forma de cambiar de vista. `IsFirstPerson()` equivale a `CameraMode == LockFirstPerson`. |
| 2 | Crítico | `Main.server.lua` | Si fallaba la carga al reaparecer, los reintentos no se ejecutaban porque `player.Character` seguía siendo el cadáver. | `needsCharacter()` recibe el personaje que se reemplaza. La reaparición reintenta mientras el jugador siga en la partida (esperas de 2 a 15 s). |
| 3 | Alto | `Main.server.lua` | Un personaje destruido sin `Humanoid.Died` dejaba al jugador sin reaparecer; `WaitForChild("Humanoid")` no tenía límite. | Respaldo con `Destroying` y `AncestryChanged`; límite de 10 s. `RequestSpawn` se ignora durante una reaparición, para que un cliente no se salte la espera. |
| 4 | Alto | `Main.client.lua`, `StartMenu.lua` | El cliente esperaba `MenuCamera` sin límite; error si `CurrentCamera` era `nil`. | El menú abre sin esperar. La cámara y `MenuCamera` se buscan en cada frame, aunque lleguen tarde. |
| 5 | Medio | `Main.client.lua`, `StartMenu.lua` | Un personaje que llegaba tras los 15 s quedaba en el mundo detrás del menú; las secciones se podían abrir durante "Entering…". | El menú se cierra solo si el personaje llega tarde. Las secciones no responden durante la entrada. |
| 6 | Bajo | `TestWorld.lua` | Margen inferior exacto de la zona segura y falta de validaciones. | La zona cubre `Y` de -4 a 32, `IsSafePosition` devuelve `false` si no recibe un `Vector3` y `Create()` construye el mundo una sola vez. |

**Cambios de comportamiento:**

- La rueda del ratón ya no llega a 1ª persona. Las pruebas de rondas anteriores que piden "zoom manual hasta 1ª persona y pulsar V" ya no aplican.
- `StartMenu.Open` recibe un tercer argumento: `StartMenu.Open(cameraController, enterWorld, getReadyHumanoid)`.

---

## 2. Verificación

- `rojo build default.project.json` genera el archivo sin errores. Rojo **no** comprueba la sintaxis Luau.
- `python tests/camera_simulation.py`: **42/42**. Es un modelo en Python de la lógica, no ejecuta los `.lua`.
- Bug #1 contrastado con el código de cámara que instala Studio (`PlayerModule/CameraModule.lua` termina en `return {}`; `BaseCamera.lua` ignora el zoom mínimo en `LockFirstPerson`).

**Correcciones a los informes anteriores:**

- La ronda 2 dio por válida la lectura de `GetCameras()` sin comprobarla, y la simulación lo ocultó porque usaba un valor inventado.
- Las rondas 1 y 2 decían que Studio no estaba disponible. Está instalado en el equipo; simplemente no se ejecutaron pruebas en él.

---

## 3. Prueba en Studio (primer paso, antes de construir encima)

Servidor con dos clientes y **Output** abierto.

| # | Prueba | Resultado esperado |
| :-- | :-- | :-- |
| 1 | Entrar | Aparecen los dos mensajes "conectado", sin errores. El menú muestra el mapa. |
| 2 | Pulsar **Play** y enseguida **Tutorial** | El panel no se abre. El personaje aparece en SafeSpawn en 1ª persona. |
| 3 | Pulsar **V** y acercar la rueda al máximo | La cámara se detiene a 4 studs. Una sola pulsación de **V** vuelve a 1ª persona, con la cámara en la cabeza. |
| 4 | En 3ª persona, retroceder contra una pared | El ratón sigue capturado y no aparece el cursor. |
| 5 | Saltar al vacío desde el borde del patio | Reaparece una sola vez en SafeSpawn. |
| 6 | Servidor: `local p = game.Players:GetPlayers()[1]; p.Character:Destroy()` | Reaparece una sola vez tras `Players.RespawnTime`. |
| 7 | Para simular un fallo de carga, añadir temporalmente `error("test")` antes de `LoadCharacterAsync()`, solo en los 2 primeros intentos tras morir | Dos avisos en Output y reaparición al tercer intento. Retirar el cambio. |
| 8 | Para simular una carga lenta, añadir temporalmente `task.wait(17)` antes de `LoadCharacterAsync()` | Aparece "Retry Play" a los 15 s y el menú se cierra solo al llegar el personaje. Retirar el cambio. |

---

## 4. Instructivo para Astra (GPT-6) — sin prompt adicional

> **Rol:** eres Astra, desarrolladora del Visionary Roblox Project (shooter-RNG-survival en Roblox con Rojo). Corrección de bugs da luz verde a mundo de prueba, zona segura, aparición, menú y cámara.
>
> **Antes de empezar:**
> 1. Lee `README.md` y este informe. Donde contradiga a los de las rondas 1 y 2, vale este.
> 2. Ejecuta `rojo build default.project.json -o build.rbxlx` y `python tests/camera_simulation.py` (42/42).
> 3. Haz o pide al lead la prueba de la sección 3. Si algo falla, repórtalo a Neon antes de seguir.
>
> **Siguiente bloque de la Fase 1, en este orden:**
> 1. **Un arma.** El cliente envía la dirección de `CameraController.GetAimCFrame()`. El servidor calcula el origen desde el personaje y valida tipos (incluidos `NaN` y vectores nulos), cadencia, alcance y línea de visión antes de aplicar daño. Sin daño si el tirador o el objetivo está en zona segura (`TestWorld.IsSafePosition`). En 3ª persona la cámara está sobre el hombro: traza primero desde la cámara para hallar el punto apuntado y después desde el personaje hacia ese punto.
> 2. **Un NPC enemigo** en el patio, con IA en el servidor, que reciba daño por el mismo sistema y no entre en la zona segura.
> 3. **Loot:** contenedor, inventario transportado, bolsa al morir y bóveda en la zona segura, con el servidor como autoridad. Al morir se suelta la bolsa y la bóveda no se toca.
> 4. **Prueba del bucle completo:** preparar → explorar → luchar → lootear → morir o volver.
>
> **Contratos que debes respetar:**
> - Para actuar ante una muerte usa `Humanoid.Died`, pero cubre también la destrucción del personaje sin `Died`. No llames a `LoadCharacterAsync` fuera de `Main.server.lua`.
> - Toda pantalla modal llama a `CameraController.SetPointerUnlocked("<Pantalla>", true/false)` y contiene un `GuiButton` visible con `Modal = true`.
> - Quien use `Humanoid.CameraOffset` suma y resta su propio delta; nunca asigna un valor absoluto.
> - No dependas de campos internos de `PlayerModule` (`GetCameras` devuelve `{}`).
> - Las decisiones abiertas del README no se inventan: constantes en `src/shared/Config/GameConfig.lua` con `-- TODO: decisión pendiente`.
> - No modifiques cámara, puntero ni menú salvo por un bug confirmado.
>
> **Entrega:** cada tarea con criterios de aceptación y prueba en Studio. Al terminar, informe para Neon con cambios, verificación (qué se ejecutó de verdad en Studio y qué no) y pendientes.

---

## 5. Zonas de mejora detectadas (NO implementadas — decisión del lead)

1. **Pruebas reales:** añadir un runtime de Luau o conectar los agentes a Studio (la instalación incluye `StudioMCP.exe`). Es la mejora más rentable: un error de sintaxis hoy pasaría todas las comprobaciones.
2. **Bordes del patio exterior:** no tiene muros y se cae al vacío. Con loot, la bolsa caería también; hay que decidir muros o una regla de recuperación.
3. **Táctil y mando:** quedan fijos en 1ª persona, porque solo `V` cambia de vista.
4. **`IsSafePosition`:** consulta `CollectionService` en cada llamada. Conviene guardar los volúmenes en caché cuando se use en cada disparo.
5. **Límite inclusivo de la zona segura:** decidir si un jugador justo en la puerta puede disparar hacia fuera o recibir daño.
6. **Fallo de carga prolongado:** el jugador reintenta en silencio; faltaría un mensaje en pantalla.
7. **Git:** las tres rondas siguen sin commit en `main`.
