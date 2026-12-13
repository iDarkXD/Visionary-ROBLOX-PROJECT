# Plan de Implementación: Unificación Gráfica *Tactical Decay* en Roblox

## Objetivo

Trasladar a código en Roblox Studio la línea gráfica definida en [guia_de_marca.md](file:///Users/arielcortes/Documents/Proyectos/Visionario/docs/guia_de_marca.md) y las referencias de `assets/ui/References/` (`Logo_proposals_*`, `Roblox_game_menu_redesign_92446907.png`, `diseno_hud_visionary.png`), cubriendo:
1. **Sistema de tema único** (`Theme.lua`) con la paleta *Tactical Decay* y las **3 fuentes unificadas** (`Oswald`, `Michroma`, `RobotoCondensed`), eliminando `Enum.Font.Gotham*` de los 30 módulos que aún la usan.
2. **Activos de marca** (logo stencil `VISIONARY`, monograma octagonal `V`, íconos de monedas y textura 9-slice para cortes a 45°).
3. **HUD rediseñado** (`Hud.lua` + `ItemSlot.lua`) incorporando tus 3 ajustes sobre la referencia:
   - Atajos de teclado alineados al **extremo izquierdo** sobre el hotbar.
   - **Vistas previas 3D reales** (`ViewportFrame` vía `ItemIcon.lua`) en los 9 slots.
   - **Pequeña vista previa 3D** del arma u objeto equipado dentro del panel inferior derecho.
4. **Menú principal y pantalla de carga** (`StartMenu.lua`, `LoadingScreen.lua`) fieles a `Roblox_game_menu_redesign_92446907.png`.
5. **Restyle de menús internos** (`MenuShell`, `InventoryPage`, `EconomyPage`, `LevelPage`, `SpinPage`, `Workshop*`, etc.).
6. **Iluminación y atmósfera** (`DayNight.lua` + `Graphics.lua`) con los 4 presets exteriores + contraste cálido de zona segura.

---

## Decisiones clave para tu revisión

> [!IMPORTANT]
> **1. Cortes a 45° en Roblox (`clip-path` no existe en Luau)**  
> Para reproducir fielmente las esquinas biseladas a 45° de los paneles y botones del mockup en Roblox sin distorsión en ningún tamaño, el plan usa una **textura blanca 9-slice (`64×64`, `ScaleType = Slice`)** tintada con `ImageColor3` y un fallback automático a `Frame` si el asset aún no está subido.

> [!IMPORTANT]
> **2. Subida de imágenes a Roblox (`rbxassetid://`)**  
> Las nuevas imágenes en `assets/ui/References/` (logo wordmark, icono `V`, íconos de monedas y 9-slice) deben subirse a Roblox para obtener sus `rbxassetid://`. Podemos subirlas directamente con el MCP de Roblox Studio (`upload_image`) si tienes Studio abierto, o dejarlas recortadas y optimizadas en `assets/ui/` con constantes listas en `Theme.lua`.

> [!NOTE]
> **3. Orden de ejecución recomendado**  
> Propongo implementar y verificar en **dos bloques** para que puedas probar rápido en Studio:
> - **Bloque 1 (Core + HUD + Menú Principal + Iluminación):** Fases 1, 2, 3, 4 y 6.
> - **Bloque 2 (Migración completa de los ~24 menús restantes):** Fase 5.  
> Si prefieres que hagamos todo de corrido en una sola pasada, dímelo al aprobar.

---

## Arquitectura de cambios

```mermaid
flowchart TD
    T["src/shared/Theme.lua (NEW)"] --> UK["src/client/UiKit.lua"]
    T --> CUR["src/shared/Currencies.lua"]
    T --> LS["src/first/LoadingScreen.lua"]
    UK --> IS["src/client/ItemSlot.lua"]
    UK --> HUD["src/client/Hud.lua"]
    IS --> HUD
    II["src/client/ItemIcon.lua (3D ViewportFrame)"] --> IS
    II --> HUD
    UK --> SM["src/client/StartMenu.lua"]
    UK --> MS["src/client/MenuShell.lua"]
    MS --> PAGES["Inventory / Economy / Levels / Spins / Workshop / Shop / Stash"]
    DN["src/client/DayNight.lua"] --> GFX["src/client/Graphics.lua"]
```

---

## Cambios propuestos

### Fase 1 — Fundación de Tema y Tokens

#### [NEW] [Theme.lua](file:///Users/arielcortes/Documents/Proyectos/Visionario/src/shared/Theme.lua)
Fuente única de verdad para colores, tipografías, opacidades, rarezas y IDs de assets:
- **Paleta:**
  - `CHARCOAL = Color3.fromRGB(20, 22, 18)` (`#141612`)
  - `PANEL = Color3.fromRGB(27, 30, 25)` (`#1B1E19`)
  - `SLOT = Color3.fromRGB(34, 38, 31)` (`#22261F`)
  - `GUNMETAL = Color3.fromRGB(46, 50, 42)` (`#2E322A`)
  - `BORDER = Color3.fromRGB(74, 80, 63)` (`#4A503F`)
  - `OLIVE = Color3.fromRGB(75, 82, 51)` (`#4B5233`)
  - `BONE = Color3.fromRGB(232, 226, 208)` (`#E8E2D0`)
  - `MUTED = Color3.fromRGB(169, 167, 149)` (`#A9A795`)
  - `AMBER = Color3.fromRGB(242, 169, 59)` (`#F2A93B`)
  - `GREEN = Color3.fromRGB(155, 212, 90)` (`#9BD45A`)
  - `CYAN = Color3.fromRGB(79, 216, 232)` (`#4FD8E8`)
  - `RED = Color3.fromRGB(212, 85, 63)` (`#D4553F`)
- **Tipografías (3 fuentes oficiales):**
  - `FONT_DISPLAY = Enum.Font.Oswald`
  - `FONT_TECH = Enum.Font.Michroma`
  - `FONT_BODY = Enum.Font.RobotoCondensed`
- **Glow de rarezas:** `RARITY_GLOW` mapeando `Common`/`Uncommon` → `0`, `Rare` → `0.28`, `Epic` → `0.38`, `Legendary` → `0.50`, `Mythic`/`Outworldly`/`Godly` → `0.65`.

#### [MODIFY] [Currencies.lua](file:///Users/arielcortes/Documents/Proyectos/Visionario/src/shared/Currencies.lua)
- Actualizar colores de `Virions` (`#9BD45A`), `HonorCoins` (`#E3B341`) y `DeathTokens` (`#D4553F`) referenciando `Theme`, y añadir campo `icon` para usar los íconos vectoriales cuando estén cargados (con fallback a la letra actual).

#### [MODIFY] [UiKit.lua](file:///Users/arielcortes/Documents/Proyectos/Visionario/src/client/UiKit.lua)
- Reemplazar constantes locales por referencias a `Theme` (`DARK`, `GOLD`, `TEXT`, `TEXT_DIM`, `LINE`, `WARNING`).
- Migrar `title` (`Oswald`), `heading` (`Michroma`), `pill` (`Michroma`), `button` (`Oswald`/`Michroma` + `RobotoCondensed` en subtítulo), `coin`.
- Añadir helpers reutilizables:
  - `UiKit.panel(parent, accentColor?)`: superficie `CHARCOAL`/`PANEL` con borde `GUNMETAL` y barra superior de `2 px` opcional.
  - `UiKit.keycap(parent, keyText)`: insignia compacta en `Michroma` para atajos (`TAB`, `R`, `L-SHIFT`, `V`).
  - `UiKit.rarityBar(parent, color, glowStrength)`: barra lateral izquierda de `3 px` + gradiente inferior progresivo para `Rare+`.

---

### Fase 2 — Preparación de Activos Gráficos

#### [MODIFY] [assets/ui/](file:///Users/arielcortes/Documents/Proyectos/Visionario/assets/ui/)
- Recortar márgenes transparentes de `Logo_proposals_for_game_VISIONARY_1dff6c58.png` → exportar optimizado a `assets/ui/logo_visionary.png` (reemplazando el logo cartoon anterior).
- Exportar `Logo_proposals_for_game_VISIONARY_593173a4.png` a `assets/ui/icon_visionary_512.png` (`512×512`).
- Generar `assets/ui/chamfer_panel.png` (`64×64`, 9-slice blanco con corte a 45°) y los 3 íconos de monedas (`coin_virion.png`, `coin_honor.png`, `coin_death.png`) a `128×128`.
- Subir a Roblox (o dejar mapeo en `Theme.ASSETS`).

---

### Fase 3 — Rediseño del HUD y Slots (Prioridad 1)

#### [MODIFY] [ItemSlot.lua](file:///Users/arielcortes/Documents/Proyectos/Visionario/src/client/ItemSlot.lua)
- **Mantener vistas previas 3D reales:** sigue usando `ItemIcon.NewWide` (para slots anchos 1–4) y `ItemIcon.New` (para slots cuadrados 5–9 e inventario), mostrando el modelo real con sus accesorios (`WeaponBuild`).
- **Estilo Tactical Decay:**
  - Reemplazar el triángulo diagonal de esquina por **barra vertical izquierda de `3 px`** en el color de rareza + **gradiente inferior progresivo** (sin glow en `Common`/`Uncommon`; creciente desde `Rare` hasta `Godly`).
  - Número del slot (`SetNumber`) movido a **esquina superior izquierda** en `Theme.FONT_TECH` (`Michroma`, `10 px`), pasando a `Theme.AMBER` cuando está seleccionado.
  - Cantidad (`xN`) movida a **esquina inferior derecha** en `Theme.FONT_DISPLAY` (`Oswald`, `14 px`).
  - Etiqueta de rol en slots anchos (`PRIMARY`, `SIDEARM`, `MELEE`) en esquina inferior derecha con `RobotoCondensed` Bold (`10 px`).
  - Estado seleccionado (`SetSelected(true)`): borde `1.5 px` en `Theme.AMBER` + línea superior de `2 px` en `Theme.AMBER`.

#### [MODIFY] [Hud.lua](file:///Users/arielcortes/Documents/Proyectos/Visionario/src/client/Hud.lua)
Reestructurar el HUD en los **3 bloques independientes** de la referencia (`diseno_hud_visionary.png` + tus 3 comentarios):

1. **Bloque Inferior Izquierdo — `VitalsPanel` (`AnchorPoint (0, 1)`, `Position (0, 28, 1, -24)`, ancho `290 px`):**
   - Barra de **Salud** (`10 px`, `Theme.GREEN`, texto `88 / 100` en `Oswald`). Si `< 25%`, barra, texto y línea superior cambian a `Theme.RED` con pulso suave.
   - Barra de **Estamina** (`7 px`, `Theme.AMBER`, porcentaje en `Oswald`; opacidad reducida cuando `exhausted`).
   - Fila inferior de **Peso / Sobrecarga**: `12.4 / 20.0 kg` en `RobotoCondensed` + badge `NORMAL` (`GREEN`), `OVERWEIGHT` (`AMBER`) o `TOO HEAVY` (`RED`).

2. **Bloque Inferior Centro — `HotbarPanel` (`AnchorPoint (0.5, 1)`, `Position (0.5, 0, 1, -24)`):**
   - **Fila de atajos alineada a la izquierda** (`Position (0, 0, 0, -26)`, `HorizontalAlignment.Left` sobre el extremo izquierdo del slot 1): `[TAB] Inventory`, `[R] Reload`, `[L-SHIFT] Sprint`, `[V] Camera`. Visible solo en teclado/ratón (oculto en Touch y Gamepad).
   - **Grupo A (Slots 1–4, Armas):** `124×66 px` (`88×56` en pantallas `< 900 px`), `gap = 7 px`, con `ItemSlot:SetWide()` y vista previa 3D real.
   - **Separación de grupo:** `18 px`.
   - **Grupo B (Slots 5–9, Acceso rápido):** `66×66 px` (`54×56` en móvil), `gap = 7 px`, con vista previa 3D real y contador `xN`.
   - Mantiene la animación de uso (`UsingSlot`), los mensajes temporales sobre el hotbar y el escalado responsive `UIScale` para móvil/PC.

3. **Bloque Inferior Derecho — `HeldItemPanel` (`AnchorPoint (1, 1)`, `Position (1, -28, 1, -24)`, ancho `330 px`):**
   - Se oculta suavemente cuando `HeldSlot` es `nil` (manos vacías).
   - **Mini vista previa 3D del objeto/arma en mano** (`86×64 px` a la izquierda del card, generada con `ItemIcon.NewWide` para armas o `ItemIcon.New` para objetos/melee; se reconstruye solo cuando cambia `entry.id`/`LookKey`).
   - **Cabecera:** Rareza + categoría (`EPIC · RIFLE` en `Michroma`) y badge de modo de disparo (`AUTO` / `SEMI` en `Theme.AMBER`) o cantidad (`x2` en consumibles).
   - **Nombre del objeto:** `item.name` en `Theme.FONT_DISPLAY` (`Oswald`, mayúsculas).
   - **Bloque inferior dinámico:**
     - *Si es arma de fuego (`weapon.ammo ~= nil`):* cargador grande (`Oswald 38 px`) `/ reserva` (`Michroma 16 px`) + nombre de munición y capacidad de cargador (`MAG 30`). Si `loaded <= mag * 0.25` o `loaded == 0`, pasa a `Theme.RED` con badge `RELOAD` / `RELOADING`.
     - *Si es consumible o melee:* resumen breve (`+50 HP · 3.5 s` o `Melee`) + `[LMB] USE` en `Michroma`.
   - *Adaptación Touch:* en pantallas táctiles se reubica sobre el lado izquierdo/superior para no chocar con los botones de disparo de `TouchControls.lua`.

4. **Bloque Superior Centro — `FightSign`:**
   - Restyle sin `UICorner` redondeado; fondo `CHARCOAL`, borde `Theme.RED` + barra superior de `2 px`, `Michroma` + `RobotoCondensed`.

---

### Fase 4 — Menú Principal y Pantalla de Carga

#### [MODIFY] [StartMenu.lua](file:///Users/arielcortes/Documents/Proyectos/Visionario/src/client/StartMenu.lua)
Implementar fielmente `Roblox_game_menu_redesign_92446907.png`:
- Contenedor lateral izquierdo tipo placa táctica (`#141612` con `BackgroundTransparency = 0.08`, borde `GUNMETAL`, 4 remaches sutiles en las esquinas y franja superior con el nuevo `LOGO_IMAGE`).
- Botón principal **`PLAY MULTIPLAYER`** (`Enter the World`) relleno en `Theme.AMBER` (`#F2A93B`), barra lateral oscura, texto en `Theme.CHARCOAL`, chevron `>` a la derecha.
- Filas de navegación (`TUTORIAL`, `CHARACTER & AURAS`, `WEAPON SKINS`, `SHOP`, `UPDATE LOG`, `STASH`, `SETTINGS`):
  - Fondo `#1B1E19`, barra vertical izquierda de `3 px` (`GUNMETAL` en reposo → `AMBER` en hover/selección), borde `1 px` `BORDER`, título en `Oswald` (`Bone`), subtítulo en `RobotoCondensed` (`Muted`).
  - En `SHOP`: texto `Spins` en `Theme.CYAN` (`RichText`) + punto indicador cian de `6 px`, tal como en el mockup.
- Subpaneles (`Tutorial`, `Settings`, `UpdateLog`, etc.) con barra superior `AMBER` y fuentes unificadas.

#### [MODIFY] [LoadingScreen.lua](file:///Users/arielcortes/Documents/Proyectos/Visionario/src/first/LoadingScreen.lua)
- Fondo `CHARCOAL`, nuevo logo/monograma, barra de progreso en `AMBER`, textos en `Michroma` y `RobotoCondensed` (eliminando Gotham).

---

### Fase 5 — Migración de Menús Internos y Eliminación de Gotham

#### [MODIFY] [MenuShell.lua](file:///Users/arielcortes/Documents/Proyectos/Visionario/src/client/MenuShell.lua)
- Fondo difuminado `CHARCOAL`, barra superior de pestañas con subrayado activo de `2 px` en `Theme.AMBER`, texto en `Michroma` y botones de cierre en `RobotoCondensed`/`Michroma`.

#### [MODIFY] Resto de módulos UI (24 archivos)
Migración sistemática de `Enum.Font.Gotham*` → `Theme.FONT_DISPLAY` / `Theme.FONT_TECH` / `Theme.FONT_BODY` y reemplazo de colores locales por `Theme`:
- Pantallas principales: `InventoryPage.lua`, `EconomyPage.lua`, `LevelPage.lua`, `SpinPage.lua`, `SettingsPage.lua`, `ShopMenu.lua`, `StashMenu.lua`, `MissionMenu.lua`.
- Taller y progresión: `WorkshopAssemble.lua`, `WorkshopCraft.lua`, `WorkshopUpgrade.lua`, `SkillTreeView.lua`, `SkillWheel.lua`, `BranchSpins.lua`, `SpinReel.lua`, `TraitList.lua`.
- Widgets y overlays: `ItemCard.lua`, `OptionList.lua`, `HoldPrompt.lua`, `TouchControls.lua`, `Tracker.lua`, `Vicinity.lua`, `Juggernauts.lua`, `Screen.lua`, `src/shared/FieldBoxes.lua`.

---

### Fase 6 — Iluminación y Atmósfera (*Tactical Decay*)

#### [MODIFY] [DayNight.lua](file:///Users/arielcortes/Documents/Proyectos/Visionario/src/client/DayNight.lua)
- Separar `twilight` en dos tablas independientes: **`dawn`** (`05:00–07:30`, niebla fría `Sat -0.25`, `Density 0.48`) y **`dusk`** (`16:30–19:00`, polvo ámbar `Sat -0.05`, `Glare 0.8`, `SunRays`).
- Actualizar **`day`** (`07:30–16:30`, nublado polvoriento `Sat -0.18`, `Density 0.40`) y **`night`** (`19:00–05:00`, luna azul oscura `Sat -0.22`, `Bloom 0.6`).
- Interpolar `BloomEffect` (`Intensity`, `Threshold`) y `SunRaysEffect` (`Intensity`) junto con `Atmosphere` y `ColorCorrectionEffect`.
- Añadir transición local suave (`1.5 s`) hacia el tinte cálido del refugio (`Tint #FFE8CC`, `Sat -0.05`) cuando el jugador esté dentro de la zona segura.

#### [MODIFY] [Graphics.lua](file:///Users/arielcortes/Documents/Proyectos/Visionario/src/client/Graphics.lua)
- Al activar `LowGraphics`, además de retirar `BloomEffect`/`SunRaysEffect`/`DepthOfFieldEffect`/`Clouds`, aplicar compensación `+0.2` a `Lighting.Brightness` para conservar visibilidad nocturna y en interiores sin bloom.

---

## Plan de Verificación

### Pruebas automatizadas y linters
1. **Build de Rojo:**
   ```bash
   rojo build -o VisionaryTest.rbxlx
   ```
2. **Auditoría de fuentes (cero referencias a `Gotham`):**
   ```bash
   grep -rn "Gotham" src/
   ```
3. **Linter y formato (si aplica):**
   ```bash
   selene src/
   python3 tests/camera_simulation.py
   ```
4. **Tests en Roblox Studio (Command Bar durante Play):**
   - Servidor: ejecutar `tests/server_modules.lua`.
   - Cliente: ejecutar `tests/client_modules.lua`.

### Verificación manual en Roblox Studio
1. **Menú principal:** abrir el juego y comprobar que `StartMenu` replica `Roblox_game_menu_redesign_92446907.png` (logo stencil, CTA ámbar, hover en filas, `Spins` en cian).
2. **HUD en 16:9 y en emulador móvil (Phone):**
   - Verificar **Vitals** (salud, estamina, estado crítico `< 25 HP`, `OVERWEIGHT`).
   - Verificar **Hotbar 4+5**: atajos alineados a la izquierda sobre el slot 1, vistas previas 3D reales en armas y consumibles, barra izquierda de rareza y glow solo en `Rare+`.
   - Verificar **Objeto en mano**: vista previa 3D real, nombre, balas/recarga (`≤ 25%` en `Rust Red`), cambio a formato consumible/melee y ocultado al guardar el objeto.
3. **Iluminación:** recorrer horas `6.2` (amanecer), `13` (día), `17.8` (atardecer) y `0` (noche) + entrar/salir del refugio + alternar `Low Graphics` en Settings.
