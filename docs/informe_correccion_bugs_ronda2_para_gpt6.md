# Informe de corrección de bugs — Ronda 2 — traspaso a GPT-6 (Astra)

**Proyecto:** Visionary Roblox Project (ver [README.md](../README.md))
**Rama de trabajo:** corrección de bugs (Claude)
**Fecha:** 2026-12-09
**Fuente:** informe de QA de Neon, ronda 2 (`informe_qa_ronda2_claude.md`), bugs #1–#8.
**Informe anterior:** [informe_correccion_bugs_para_gpt6.md](informe_correccion_bugs_para_gpt6.md)
**Estado:** ✅ **LUZ VERDE**: los 8 bugs están corregidos y verificados por simulación y build. Falta la prueba manual en Studio (sección 3).

---

## 1. Puntos débiles corregidos

| # | Severidad | Archivo | Problema | Corrección |
| :-- | :-- | :-- | :-- | :-- |
| 1 | Crítico | `CameraController.lua` | Si otro sistema ponía la cámara en `Scriptable`, `restoreCamera()` la hacía orbitar alrededor del pivot antiguo. | `restoreCamera()` solo deshace el drag si la cámara sigue siendo controlable (`Custom` y sin VR). Si no, limpia el estado sin tocar `CFrame`. |
| 2 | Crítico | `CameraPointer.lua` | El offset de hombro se quitaba con igualdad estricta: se perdía o se acumulaba (+1,75 studs en cada cambio de vista). | Se resta solo el delta propio (`CameraOffset -= SHOULDER_OFFSET`) si el humanoid sigue existiendo. Antes: 8,75 studs tras 5 cambios; ahora: 0. |
| 3 | Crítico | `CameraPointer.lua` / `CameraController.lua` | En 3ª persona el shift-lock retenía el ratón aunque hubiera una UI modal abierta. | Nueva API `CameraController.SetPointerUnlocked(reason, unlocked)`. Mientras alguna razón esté activa, se libera el shift-lock y se devuelve el cursor nativo. |
| 4 | Alto | `CameraPointer.lua` | Se podía guardar `LockCenter`, `LockCurrentPosition` o `CameraRelative` como estado "previo" y restaurar un ratón bloqueado. | El estado se guarda saneado: los bloqueos pasan a `Default` y `CameraRelative` a `MovementRelative`. Se usa el booleano `shiftLockActive` en lugar de `savedMouseBehavior == nil`. |
| 5 | Alto | `CameraController.lua` | Pegado de espaldas a una pared en 3ª persona (PopperCam a < 1 stud), el juego creía estar en 1ª persona y soltaba el shift-lock. | `isViewFirstPerson` usa la **perspectiva elegida**: `LockFirstPerson`, o el zoom que pidió el jugador según `PlayerModule:GetCameras().activeCameraController:GetCameraToSubjectDistance()`. La compresión por pared se ignora. |
| 6 | Alto | `StartMenu.lua` | La cámara seguía libre detrás del menú; `Open` no era idempotente y no existía `Close`. | La cámara queda en `Scriptable` en un encuadre fijo mientras el menú está abierto. Usa la parte `Workspace.MenuCamera` si existe; si no, congela la vista actual. Nuevos `StartMenu.Close()` e `IsOpen()`. El estado se reserva antes de cualquier espera y se comprueba después de cada una. "Play" llama a `Close()` y luego a `CameraController.Init()`. |
| 7 | Medio | `CameraPointer.lua` | El puntero estaba descentrado respecto a `GetAimCFrame()`. | `AnchorPoint = (0.5, 0.5)`. Roblox dibuja los sprites de cursor centrados en la posición del ratón. |
| 8 | Medio | `StartMenu.lua` | Se suponía que una sección sin texto era Settings; faltaba listener de `PreferredInput` y `ButtonB`. | Las secciones tienen `id`, `title`, `subtitle` y `summary`. El botón "Camera Drag" solo aparece en `id == "Settings"`. Hay listener de `PreferredInput` (selecciona un botón al cambiar a mando) y `ButtonB` vuelve al listado. Las conexiones se desconectan en `Close()`. |

### API actualizada de `CameraController`

```lua
CameraController.Init()
CameraController.GetAimCFrame()                      -- usar para disparos/raycasts
CameraController.GetBaseCFrame()
CameraController.SetDragEnabled(bool)
CameraController.IsDragEnabled()
CameraController.IsFirstPerson()                     -- perspectiva elegida (ignora la compresión por pared)
CameraController.SetPointerUnlocked(reason, bool)    -- NUEVO: pantallas modales
```

**Contrato para cualquier UI modal** (inventario, alijo, tienda, mapa, reportes):

```lua
CameraController.SetPointerUnlocked("Inventory", true)   -- al abrir
CameraController.SetPointerUnlocked("Inventory", false)  -- al cerrar (también si se destruye la UI)
```

En 1ª persona, Roblox exige además que la pantalla tenga un `GuiButton` visible con `Modal = true` para soltar el ratón.

**Contrato para `Humanoid.CameraOffset`:** cualquier sistema que lo use (agacharse, lean, bobbing) debe **sumar y restar su propio delta**, nunca asignar un valor absoluto. Si no, borra el offset de hombro de `CameraPointer`, y viceversa.

---

## 2. Verificación realizada

- `rojo build default.project.json`: compila sin errores. `Client` contiene `CameraController`, `CameraPointer` y `StartMenu` (ModuleScripts) y `Main` (LocalScript).
- `python tests/camera_simulation.py`: **33/33** (había 23). Las 10 nuevas cubren lo que pidió Neon:
  - cambio `Custom → Scriptable` antes de `restoreCamera()` (#1);
  - edición externa de `CameraOffset` (#2);
  - UI modal en 1ª y 3ª persona (#3);
  - estado previo bloqueado (#4);
  - jugador pegado a una pared y zoom manual a 1ª persona (#5).
- **Limitación:** no hay un runtime de Luau ni Roblox Studio disponibles. Los bugs #6, #7 y #8 son de UI/ciclo de vida y no se pueden simular; deben verificarse en Studio.

---

## 3. Prueba manual pendiente en Studio (antes de construir encima)

1. **Menú (#6):** al entrar, la cámara no rota ni hace zoom detrás del menú (prueba el clic derecho y la rueda). "Play" lo cierra y la cámara vuelve al personaje en 1ª persona.
2. **Mando (#8):** abre el menú con teclado y conecta un mando; se selecciona un botón. Entra en "Settings" y pulsa **B**: vuelve al listado. "Camera Drag" solo aparece en Settings.
3. **Puntero (#7):** en 1ª persona el puntero queda centrado sobre el punto de mira.
4. **Pared (#5):** en 3ª persona, retrocede contra una pared. El shift-lock se mantiene y el cursor nativo no aparece.
5. **Hombro (#2):** alterna `V` 10 veces. En 1ª persona la cámara está en la cabeza, sin desplazamiento lateral.
6. **Modal (#3):** desde la barra de comandos, ejecuta `require(game.Players.LocalPlayer.PlayerScripts.Client.CameraController).SetPointerUnlocked("Test", true)` en 3ª persona. El ratón queda libre. Con `false` vuelve el shift-lock.
7. **Scriptable (#1):** en 3ª persona y girando rápido, ejecuta `workspace.CurrentCamera.CameraType = Enum.CameraType.Scriptable`. La cámara se queda donde está, sin saltar.
8. Repite la lista de la ronda 1 (zoom de 12 studs, drag, chat con "v").
9. En **Output**, solo deberían aparecer la línea "cliente conectado" y ningún `warn` de `CameraController`. Si aparece el warn de PlayerModule, la detección de zoom manual a 1ª persona está desactivada: avisa a QA.

---

## 4. Instructivo para Astra (GPT-6) — sin prompt adicional

> **Rol:** eres Astra, desarrolladora del Visionary Roblox Project (shooter-RNG-survival en Roblox con Rojo). La rama de corrección de bugs entregó luz verde en la ronda 2: cámara, puntero y menú de inicio están estabilizados.
>
> **Antes de empezar:**
> 1. Lee `README.md`, este informe y el de la ronda 1.
> 2. Ejecuta `rojo build default.project.json -o build.rbxlx` y `python tests/camera_simulation.py` (33/33).
> 3. Haz la prueba manual de la sección 3. Si algo falla, documéntalo para Neon antes de seguir.
>
> **Prioridad: congelar cámara y menú y volver a la Fase 1.** No añadas más pantallas ni características de las Fases 5 y 6 hasta terminar el vertical slice. En este orden:
> 1. **Mundo de prueba:** zona segura central y un área exterior. Límites de la zona segura consultables en el servidor (volúmenes etiquetados con `CollectionService`). Añade una parte `Workspace.MenuCamera` (anclada, invisible, `CanCollide = false`) para el encuadre del menú.
> 2. **Spawn controlado:** el personaje no debe estar expuesto mientras el menú está abierto. Opción recomendada: `Players.CharacterAutoLoads = false` y un `RemoteEvent` "RequestSpawn" que el servidor atiende tras "Play", con validación de que el jugador aún no tiene personaje.
> 3. **Una arma:** el cliente envía origen y dirección desde `CameraController.GetAimCFrame()`; el **servidor** valida (cadencia, alcance, línea de visión, origen cercano a la cabeza) y aplica el daño. Si hay ADS, usa `SetDragEnabled(false)`. El recoil no debe escribir en `Humanoid.CameraOffset` con valores absolutos.
> 4. **Un NPC enemigo** con IA en el servidor, que reciba daño con el mismo sistema.
> 5. **Loot:** contenedores, inventario transportado, bolsa de loot al morir y bóveda protegida, con el servidor como autoridad (reglas del README). Las pantallas de inventario y bóveda deben llamar a `CameraController.SetPointerUnlocked("<Pantalla>", true/false)` y tener un botón `Modal = true`.
> 6. **Prueba del bucle completo:** preparar → explorar → luchar → lootear → morir o volver.
>
> **Reglas de trabajo:**
> - Módulos compartidos en `src/shared` (`.lua`), servidor en `src/server`, cliente en `src/client`, inicializados desde los `Main`.
> - **No inventes las decisiones abiertas del README:** ponlas como constantes en `src/shared/Config/GameConfig.lua` marcadas `-- TODO: decisión pendiente`.
> - No modifiques `CameraController`, `CameraPointer` ni `StartMenu` salvo por un bug confirmado. Si los tocas, amplía `tests/camera_simulation.py`.
> - Cada tarea con criterios de aceptación, `rojo build` y prueba en Studio. Al terminar, entrega un informe con este formato (cambios, verificación, pendientes) para QA (Neon).

---

## 5. Zonas de mejora detectadas (NO implementadas — decisión del lead)

1. **Dependencia de un campo interno de Roblox:** el bug #5 lee `activeCameraController` del PlayerModule. Si Roblox lo cambia, el código avisa con un `warn` y sigue funcionando, pero sin detectar el zoom manual a 1ª persona. Alternativa estable: impedir el zoom manual a 1ª persona en `Classic` (zoom mínimo de 3ª persona permanente) y que `V` sea la única forma de cambiar de vista. Es una decisión de diseño.
2. **Personaje expuesto durante el menú:** ya no se ve, pero sigue spawneado en el mundo. Hace falta el spawn controlado por el servidor (punto 2 del instructivo).
3. **Pipeline único de offsets de cámara** (drag, hombro, recoil, shake, lean) en lugar de que cada sistema escriba en `CFrame` o `CameraOffset`. Eliminaría de raíz los bugs de este tipo (#2 de ambas rondas).
4. **Configuración centralizada** (`CameraConfig` / `MenuConfig`) para el menú de ajustes y la accesibilidad. Las teclas `V` y `L` siguen fijas en el código.
5. **Menú:** el ajuste "Camera Drag" no se guarda entre sesiones (habría que guardarlo en DataStore desde el servidor). Los textos de las secciones están en el código y no hay soporte de localización.
6. **Mando y táctil:** no hay forma de cambiar de vista (`V`) ni de hacer opaco el puntero (`L`) sin teclado. Se podría resolver con `ContextActionService`.
7. **Tests en Luau real** (Lune o TestEZ, con selene y stylua). La simulación en Python replica la lógica, pero no valida la sintaxis Luau ni la UI.
8. **Git:** todo el trabajo de ambas rondas sigue sin commitear en `main` (ver mensaje al lead).
