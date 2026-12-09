# Informe de corrección de bugs — traspaso a GPT-6 (Astra)

**Proyecto:** Visionary Roblox Project (ver [README.md](../README.md))
**Rama de trabajo:** corrección de bugs (Claude)
**Fecha:** 2026-12-09
**Fuente:** informe de QA de Neon (`informe_qa_claude.md`), hallazgos #1–#7.
**Estado:** ✅ **LUZ VERDE** — los 7 hallazgos están corregidos y verificados. Se puede continuar con la Fase 1 del planner.

---

## 1. Qué cambió

| Archivo | Cambio |
| :--- | :--- |
| `src/client/CameraController.client.lua` | **Eliminado.** Era un LocalScript suelto (sin trackear en Git). |
| `src/client/CameraController.lua` | **Nuevo `ModuleScript`** con la misma funcionalidad (toggle 1ª/3ª persona con `V` + drag de cámara), con todas las correcciones y una API pública. |
| `src/client/Main.client.lua` | Ahora hace `require` del módulo y llama a `CameraController.Init()`. Es el único punto de entrada del cliente. |
| `src/shared/README.server.lua` | **Eliminado** (se compilaba como `Script` dentro de `ReplicatedStorage`). |
| `src/shared/.gitkeep` | **Nuevo.** Mantiene la carpeta en Git; Rojo lo ignora (verificado). |
| `default.project.json` | `StarterPlayer.CameraMaxZoomDistance = 12` (límite de zoom anti "wall-peek"). |
| `tests/camera_simulation.py` | **Nuevo.** Simulación numérica de regresión (17 comprobaciones). |

### API pública de `CameraController`

```lua
local CameraController = require(script.Parent.CameraController) -- desde src/client

CameraController.Init()                  -- ya lo llama Main.client.lua; idempotente
CameraController.GetAimCFrame()          -- CFrame que se ve en pantalla. USAR PARA DISPAROS/RAYCASTS.
CameraController.GetBaseCFrame()         -- CFrame sin el offset de drag
CameraController.SetDragEnabled(bool)    -- p. ej. false durante ADS
CameraController.IsDragEnabled()
CameraController.IsFirstPerson()         -- true en LockFirstPerson o con la cámara a < 1 stud del foco
```

---

## 2. Puntos débiles corregidos

| # | Severidad | Problema | Corrección |
| :-- | :-- | :-- | :-- |
| 1 | Crítico | Leer `camera.CFrame` daba valores distintos según el momento del frame (con o sin drag) → desfase entre mira y trayectoria. | `GetAimCFrame()` devuelve siempre el CFrame que se está mostrando en pantalla, sea cual sea la fase del frame. Las armas **deben** usarlo en vez de `workspace.CurrentCamera.CFrame`. `SetDragEnabled(false)` permite quitar el drag al apuntar. |
| 2 | Crítico | La restauración usaba igualdad estricta; si otro script tocaba la cámara (recoil, shake) el drag quedaba sumado para siempre. | Se guarda el offset aplicado y se deshace con `appliedOffset:Inverse() * current`. Solo se quita lo nuestro; los cambios de otros scripts se conservan. En la simulación, la versión antigua derivaba **140°** en 3 s; la nueva, **0°**. |
| 3 | Alto | En 3ª persona la cámara giraba sobre sí misma (personaje descentrado 0,42 studs a 8 m, 21 studs a 400 m). | El drag es ahora una órbita alrededor de `camera.Focus.Position`: el personaje queda centrado y se conserva la distancia. En 1ª persona el foco es la cabeza, así que equivale a girar en el sitio. |
| 4 | Alto | Cerca de la vertical, `atan2` era inestable (sacudidas de hasta 3°) y aparecía roll. | El drag se escala por la componente horizontal de la mirada (`cos(pitch)`), y por debajo de 0,05 se ignora el yaw. Con el pitch a 88–90° pasa de 3° a 0°; mirando en horizontal el efecto se mantiene intacto. |
| 5 | Medio | `V` funcionaba en estados no válidos (cutscene, VR…); el zoom mínimo se restauraba en el mismo frame (carrera); `math.clamp` podía lanzar un error. | `InputBegan` comprueba `CameraType == Custom` y `not VREnabled`. El zoom mínimo se restaura solo cuando la cámara llega de verdad a la distancia de 3ª persona (o tras 1 s si una pared lo impide). El clamp usa `math.max(min, max)`. |
| 6 | Medio | Con zoom manual a 1ª persona en modo Classic había que pulsar `V` dos veces; el zoom máximo de 400 studs permitía hacer wall-peek. | La decisión del toggle usa el estado visual real (`IsFirstPerson`). El zoom máximo es 12 (módulo y `default.project.json`). |
| 7 | Bajo | `.server.lua` dentro de `src/shared`. | Eliminado y sustituido por `.gitkeep`. |

### Verificación realizada

- `rojo build` (Rojo 7.7.1): árbol correcto → `Client/CameraController` (ModuleScript), `Client/Main` (LocalScript), `Server/Main` (Script), `Shared` (Folder vacío), `CameraMaxZoomDistance = 12`.
- `python tests/camera_simulation.py` → **17/17**. Reproduce cada bug con la lógica antigua y comprueba la nueva, incluidas las fases del frame (`Input-1` → CameraModule → `Last` → scripts externos).
- **Limitación:** no había un runtime de Luau ni Roblox Studio disponibles, así que **falta probar en Studio** (lista abajo). La simulación replica la lógica 1:1, pero no ejecuta el Luau real.

### Prueba manual pendiente en Studio (5 min, hacerla antes de construir encima)

1. Play: arranca en 1ª persona; en Output aparece "cliente conectado" sin errores.
2. Girar rápido con el ratón: se nota un drag leve que vuelve al centro al parar.
3. Pulsar `V`: pasa a 3ª persona a ~8 studs; el personaje sigue centrado al girar rápido.
4. En 3ª persona, hacer zoom con la rueda hasta 1ª persona y pulsar `V` una vez: vuelve a 3ª persona.
5. El zoom no pasa de 12 studs.
6. Mirar arriba y abajo del todo girando: sin sacudidas ni roll.
7. Escribir en el chat una frase con "v": no cambia de cámara.
8. Morir y reaparecer: la cámara funciona igual.

---

## 3. Notas técnicas para quien continúe

- **Disparos:** construir el rayo con `CameraController.GetAimCFrame()` en el cliente y **validar el impacto en el servidor** (el planner exige daño validado en servidor). Nunca confiar en el CFrame del cliente para aplicar daño.
- **Recoil / screen shake:** pueden aplicarse ya sin romper la cámara (Bug #2 resuelto), pero la recomendación es centralizarlos en el módulo de cámara (ver mejoras).
- **Prioridades de render ocupadas:** `VisionaryRestoreCamera` (`Input - 1`) y `VisionaryCameraDrag` (`Last`). No reutilizar esos nombres.
- El límite de zoom de 12 studs se aplica en el cliente; un exploiter puede saltárselo. El anti-wall-peek real necesita comprobaciones de visibilidad en el servidor.

---

## 4. Instructivo inicial para Astra (GPT-6) — listo para usar, sin prompt adicional

> **Rol:** eres Astra, desarrolladora del Visionary Roblox Project (shooter-RNG-survival en Roblox, gestionado con Rojo). La rama de corrección de bugs ya entregó luz verde: el sistema de cámara está estable y expone `CameraController.GetAimCFrame()`.
>
> **Antes de empezar:**
> 1. Lee `README.md` (planner y reglas confirmadas) y este informe.
> 2. Ejecuta `rojo build default.project.json -o build.rbxlx` y `python tests/camera_simulation.py`; ambos deben pasar.
> 3. Haz la prueba manual de cámara en Studio (sección 2). Si algo falla, documéntalo y avisa al lead antes de seguir.
>
> **Tu objetivo: completar la Fase 1 — vertical slice jugable**, en este orden y con entregas pequeñas:
> 1. **Mundo de prueba:** zona segura central y un área exterior conectada. Marca los límites de la zona segura con partes o volúmenes etiquetados (`CollectionService`), consultables desde el servidor.
> 2. **Una arma:** el cliente envía la intención de disparo (origen y dirección desde `GetAimCFrame()`) por un `RemoteEvent`; el **servidor** valida (cadencia, distancia, línea de visión, origen cercano a la cabeza del personaje) y aplica el daño. Usa `CameraController.SetDragEnabled(false)` si implementas ADS.
> 3. **Un NPC enemigo** con IA simple en el servidor (patrulla, persigue, ataca) que recibe daño con el mismo sistema.
> 4. **Loot:** contenedores, inventario transportado, bolsa de loot al morir y bóveda protegida, todo con el servidor como autoridad. Al morir se suelta la bolsa transportada y la bóveda no se toca (reglas del README).
> 5. **Prueba del bucle completo:** preparar → explorar → luchar → lootear → morir o volver.
>
> **Reglas de trabajo:**
> - Código compartido como `ModuleScript` (`.lua`) en `src/shared`; servidor en `src/server`; cliente en `src/client`, inicializado desde `Main.client.lua` / `Main.server.lua`. No uses `.server.lua` ni `.client.lua` fuera de su carpeta.
> - Las **decisiones abiertas** del README (tiempo de AFK, duración y acceso a la bolsa, reseteo de tokens, capacidades, límites del mapa) **no las inventes**: déjalas como constantes en un módulo de configuración (p. ej. `src/shared/Config/GameConfig.lua`), con un valor provisional marcado `-- TODO: decisión pendiente`, y anótalas en tu informe.
> - No reescribas `CameraController.lua` salvo para un bug confirmado; si lo tocas, actualiza `tests/camera_simulation.py`.
> - Cada tarea debe tener criterios de aceptación y verificarse con `rojo build` más una prueba en Studio. Al terminar, entrega un informe con el mismo formato que este (cambios, verificación, pendientes) para QA (Neon).

---

## 5. Zonas de mejora detectadas (NO implementadas — pendientes de decisión del lead)

1. **Pipeline de offsets de cámara** (base → drag → recoil → shake → lean) en un único `RenderStepped`, para que recoil y shake no escriban directamente en `camera.CFrame`.
2. **Configuración de cámara en `src/shared/Config/CameraConfig.lua`** (distancias, intensidad del drag, tecla), lista para el menú de ajustes de la Fase 6 y para desactivar el drag por accesibilidad o mareo.
3. **Bloqueo del toggle por contexto:** no hay `SetToggleEnabled`. `V` debería pausarse en menús, ADS, refugio AFK y espectador del Coliseo.
4. **Soporte para móvil y mando:** el toggle solo existe con la tecla `V`. Conviene usar `ContextActionService` con un botón táctil y un botón de mando.
5. **Anti-wall-peek en el servidor:** el límite de 12 studs es solo del cliente.
6. **Tests en Luau real:** añadir Lune o TestEZ, más `selene` y `stylua`, y extraer la matemática del drag a un módulo puro para probarla en Luau en lugar de en la simulación de Python.
7. **Flujo de Git:** los cambios de este informe aún no están commiteados (ver mensaje al lead). Conviene acordar ramas por tarea (`fix/...`, `feat/...`) y revisión antes de integrar en `main`, como recomienda el README.
