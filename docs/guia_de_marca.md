# VISIONARY — Guía de Marca y Línea Gráfica (v1.0)

**Dirección visual:** *Tactical Decay* (Post-apocalíptico moderno semi-realista)  
**Género:** Shooter de supervivencia PvE (zombies) / PvP / RPG / Loot / RNG en Roblox  

---

## 1. Identidad y Pilares de Referencia

La línea gráfica de **VISIONARY** combina la sobriedad táctica y el desgaste realista del mundo exterior con una interfaz limpia y moderna que da protagonismo a la progresión, el loot y las rarezas.

| Pilar | Referencia | Qué tomamos |
|---|---|---|
| **Referencia principal (Roblox)** | **Aftermath** | Estándar de supervivencia post-apocalíptica semi-realista en Roblox: proporciones y equipo táctico creíble, desgaste urbano/rural, lectura clara en combate y UI limpia. |
| **Atmósfera y mundo** | **The Last of Us** | Naturaleza reclamando el asfalto, iluminación natural melancólica, polvo y niebla contenida, y fuerte contraste emocional entre refugios humanos cálidos y exteriores hostiles. |
| **Combate, loot y progresión** | **Call of Duty: Zombies** | Energía en el combate contra hordas, lectura instantánea de rarezas, perks/mejoras y cofres, presión nocturna y feedback de impacto contundente. |

---

## 2. Logotipo, Monograma e Iconografía

- **Wordmark (`VISIONARY`):** Tipografía stencil militar en color hueso (`#E8E2D0`) con desgaste sutil y franja diagonal *hazard* en ámbar (`#F2A93B`).
- **Monograma / Icono (512×512):** Letra `V` en stencil sobre placa carbón/oliva (`#262A21`) con borde ámbar (`#F2A93B`). Alternativa para A/B testing en Roblox: busto de superviviente en primer plano con visor/equipo táctico.
- **Área de respeto:** Equivalente a la altura de la `V` alrededor del logotipo.
- **Tamaños mínimos:** `160 px` de ancho para el wordmark completo; `48 px` para el icono.
- **Monedas (íconos vectoriales propios, sin letras sueltas):**
  - **Virions:** Partícula viral estilizada (`#9BD45A`).
  - **Honor Coins:** Medalla/insignia militar (`#E3B341`).
  - **Death Tokens:** Placa *dogtag* con calavera (`#D4553F`).

---

## 3. Paleta de Colores

Base militar desaturada para el mundo y los fondos, más acentos funcionales controlados para menús, combate y progresión. Lista para centralizar en `src/shared/Theme.lua`.

| Nombre | HEX | `Color3.fromRGB` | Rol |
|---|---|---|---|
| **Charcoal** | `#141612` | `Color3.fromRGB(20, 22, 18)` | Fondo principal de menús y HUD |
| **Gunmetal** | `#2E322A` | `Color3.fromRGB(46, 50, 42)` | Bordes, divisores y slots vacíos |
| **Olive** | `#4B5233` | `Color3.fromRGB(75, 82, 51)` | Paneles secundarios y acentos tácticos |
| **Bone** | `#E8E2D0` | `Color3.fromRGB(232, 226, 208)` | Texto principal |
| **Muted Ash** | `#A9A795` | `Color3.fromRGB(169, 167, 149)` | Texto secundario y metadatos |
| **Hazard Amber** | `#F2A93B` | `Color3.fromRGB(242, 169, 59)` | **Color de marca**, CTA principal, foco activo y alertas |
| **Signal Green** | `#9BD45A` | `Color3.fromRGB(155, 212, 90)` | Salud, XP y Virions |
| **Scan Cyan** | `#4FD8E8` | `Color3.fromRGB(79, 216, 232)` | **Solo** habilidades, árbol de skills y Spins |
| **Rust Red** | `#D4553F` | `Color3.fromRGB(212, 85, 63)` | Daño, PvP, peligro crítico y Death Tokens |

### Escala de Rarezas (`ItemCatalog.RARITIES`)
Se conservan los 8 colores reconocidos por el mercado de Roblox, presentados con **borde izquierdo grueso (etiqueta militar) + glow progresivo**:

- **Common** (`#B0B8BA`) y **Uncommon** (`#50EB64`): Sin glow.
- **Rare** (`#46AAFF`) y **Epic** (`#B450FF`): Degradado interno sutil desde la base.
- **Legendary** (`#FFCD46`): Degradado interno + halo exterior suave.
- **Mythic** (`#FF3038`), **Outworldly** (`#FF46CD` / `#3CF0FF`) y **Godly** (`#FFECBE`): Aura completa para que el brillo se sienta ganado.

---

## 4. Sistema Tipográfico (3 Fuentes Unificadas)

Se elimina por completo `Enum.Font.Gotham*` (retirada por Roblox) y se unifica toda la interfaz en **3 fuentes nativas**:

| Nivel | Fuente Roblox | Uso | Tamaños sugeridos |
|---|---|---|---|
| **01 · Display y Títulos** | `Enum.Font.Oswald` (Bold) | Títulos de pantalla, nombres de zonas, números grandes de impacto | `40–72 px` (mayúsculas) |
| **02 · Técnica, Botones y HUD** | `Enum.Font.Michroma` | Encabezados de sección, botones (CTA), badges tácticos, contadores HUD | `13–24 px` (mayúsculas) |
| **03 · Cuerpo, Datos y Loot** | `Enum.Font.RobotoCondensed` | Descripciones, listas, inventario, pesos, etiquetas de loot y texto general | `14–18 px` (normal/bold) |

---

## 5. Lenguaje de Interfaz (UI / HUD)

- **Geometría:** Esquinas cortadas a **45°** en paneles, tarjetas, slots y botones (nunca bordes muy redondeados).
- **Jerarquía de paneles:** Fondo `Charcoal` (`#141612` / `#1B1E19`), borde `1 px` en `Gunmetal` y **línea superior de `2 px` en `Hazard Amber`** en el panel o pestaña activa.
- **Botones:**
  - *Primario (CTA):* Fondo `Hazard Amber` (`#F2A93B`), texto `Charcoal`, `Michroma`, glow ámbar sutil.
  - *Secundario:* Fondo `#22261F`, borde `1 px` en `#4A503F`, texto `Bone`.
- **HUD:** Barras limpias y delgadas (Salud en `Signal Green`, Estamina en `Hazard Amber`); slots del hotbar con fondo oscuro y borde iluminado según rareza o selección activa.
- **Mobile-first:** Texto mínimo de `14 px`, áreas táctiles de al menos `44×44 px` y centro de pantalla despejado.

---

## 6. Mundo e Iluminación (`DayNight.lua` + Zona Segura)

El mundo exterior se mantiene desaturado (`Saturation ≤ -0.05`) para que la silueta de los enemigos, el loot y la UI destaquen con claridad. Se separa `twilight` en **amanecer frío** y **atardecer ámbar**.

| Preset | Horario | Atmósfera | Parámetros base (`Lighting` / `Atmosphere` / `Post`) |
|---|---|---|---|
| **01 · Amanecer** | `05:00 – 07:30` | Frío, niebla baja, silencio | `Brightness 1.6` · `Ambient #4A5058` · `Outdoor #7C8690` · `Density 0.48` · `Haze 3.0` · `Sat -0.25` · `Tint #E6ECF0` · `Bloom 0.25` |
| **02 · Día nublado** | `07:30 – 16:30` | Luz plana y polvorienta, lectura clara | `Brightness 2.4` · `Ambient #5E5A50` · `Outdoor #8E887A` · `Density 0.40` · `Haze 2.6` · `Sat -0.18` · `Tint #F0EAD8` · `Bloom 0.30` |
| **03 · Atardecer de polvo** | `16:30 – 19:00` | Contraluz ámbar, siluetas, sube la tensión | `Brightness 2.2` · `Ambient #5A4434` · `Outdoor #8C6A4C` · `Density 0.45` · `Haze 3.2` · `Glare 0.8` · `Sat -0.05` · `Tint #FFE2C0` · `Bloom 0.45` · `SunRays 0.12` |
| **04 · Noche** | `19:00 – 05:00` | Oscuridad real; linterna y loot como guías | `Brightness 1.2` · `Ambient #1E2430` · `Outdoor #38425A` · `Density 0.36` · `Haze 1.6` · `Sat -0.22` · `Tint #C8D4F0` · `Bloom 0.60` |
| **05 · Refugio (zona segura)** | Local (noche) | Isla cálida de seguridad frente al exterior frío | Luces de obra `#FFC27A` (sombras solo en 2–3 luces) · guirnaldas `#FFB45C` sin sombras · fogata parpadeante `#FF8A3C` · `ColorCorrection` local `Tint #FFE8CC`, `Sat -0.05` (Tween `1.5 s`) |

**Low Graphics (`Graphics.lua`):** Desactivar `BloomEffect` y `SunRaysEffect` y sumar `+0.2` a `Brightness` para mantener legibilidad en dispositivos modestos.

---

## 7. Reglas de Uso (Sí / No)

### SÍ
- Usar cortes a 45° en contenedores, tarjetas y botones.
- Reservar `Hazard Amber` para marca, acción principal y foco.
- Aplicar glow únicamente a rarezas `Rare+`, habilidades y `Spins`.
- Mantener contraste térmico: **cálido = refugio seguro / frío = exterior peligroso**.
- Garantizar lectura nocturna a `40 studs` con linterna y señales de loot.

### NO
- No aplicar glow o neón a fondos, paneles base ni párrafos.
- No usar `Scan Cyan` fuera de habilidades, árbol de skills y `Spins`.
- No mezclar esquinas redondeadas ni estética cartoon/cómic.
- No hacer noches negras totales (frustran en móvil).
- No depender exclusivamente del `Bloom` para diferenciar rarezas o botones.

---

## 8. Adaptación al Mercado de Roblox

- **Icono (512×512):** Alto contraste, sin texto pequeño; probar 2–3 variantes con A/B testing en Creator Hub.
- **Miniaturas (1920×1080):** Superviviente en primer plano + amenaza (zombie / Juggernaut) + loot visible. Colocar el logo a la izquierda (Roblox cubre la esquina inferior derecha).
- **Madurez:** Violencia moderada estilizada (impactos y partículas oscuras, sin gore explícito) para mantener alcance en audiencia 13+.
- **Coherencia técnica:** Centralizar colores y fuentes en `src/shared/Theme.lua`, migrar `UiKit.lua` y actualizar los presets de `DayNight.lua`.
