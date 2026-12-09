# Informe de QA de cámara para Neon

**Proyecto** — Visionary Roblox Project  
**Fecha** — 9 de diciembre de 2026  
**Estado** — Implementado y compilado con Rojo. Prueba en Studio y visto bueno de Opus pendientes.

## Cambios

- **Primera persona.** El jugador entra en esta vista al iniciar. Con teclado y ratón, se muestra un puntero translúcido en el centro mientras la cámara captura el ratón. Mantener **L** pulsada lo vuelve opaco. Soltarla restablece la transparencia.
- **Tercera persona.** **V** cambia de vista y activa automáticamente el *shift-lock* con teclado y ratón. El puntero se oculta, la cámara se desplaza sobre el hombro derecho y el personaje se orienta hacia donde mira la cámara. El ratón gira la vista sin mantener pulsado un botón.
- El arrastre horizontal sigue activo en ambas vistas. El proyecto conserva el límite de zoom de 12 studs. La cámara y el puntero se integran desde [CameraController.lua](../src/client/CameraController.lua) y [CameraPointer.lua](../src/client/CameraPointer.lua).

## Verificación realizada

- `rojo build default.project.json -o <ruta-temporal>.rbxlx` completó y el archivo generado contiene ambos módulos.
- `python tests/camera_simulation.py` pasó **23 de 23 comprobaciones**. La simulación cubre el arrastre, el zoom y las reglas del puntero. La captura del ratón, la orientación del personaje y el aspecto del cursor requieren Studio.

## Pruebas en Roblox Studio

Abre el proyecto sincronizado con Rojo y ejecuta **Play**. Revisa **Output** durante las pruebas.

| Prueba | Resultado esperado |
| --- | --- |
| Entrar y mantener **L**, luego soltarla | En primera persona, el puntero central empieza translúcido, se vuelve opaco al mantener **L** y recupera la transparencia al soltarla. |
| Pulsar **V**, mover el ratón y caminar lateralmente | En tercera persona, el puntero desaparece y el encuadre pasa al hombro derecho. El ratón gira la vista sin clic derecho y el personaje sigue la orientación horizontal de la cámara. **L** deja el puntero oculto. |
| Alternar varias veces con **V**, incluso cerca de una pared. Luego acercar el zoom manualmente hasta primera persona y pulsar **V** | El bloqueo y el puntero corresponden a la vista actual. Desde el zoom manual, una pulsación vuelve a tercera persona. El zoom sigue limitado a 12 studs. |
| Girar lento y rápido en ambas vistas, mirar casi en vertical y dejar de girar | El arrastre se opone al giro horizontal, vuelve suavemente a su posición de reposo y evita sacudidas cerca de la vertical. Comprueba también que el movimiento y la sensibilidad se sientan como antes. |
| Abrir el menú, escribir **v** y **l** en el chat y cambiar de ventana | El menú y el chat reciben la entrada normal. Al devolver el foco al juego, se recupera el puntero o el bloqueo que corresponda a la vista. |
| Reaparecer desde cada vista y probar el giro táctil en el emulador móvil | Tras reaparecer, la cámara responde a **V** y el puntero corresponde a la vista. Con entrada táctil, el giro funciona y el puntero de teclado y ratón permanece oculto. |

## Entrega a Opus

Neon registra cada prueba como aprobada o fallida. Si hay un fallo, incluye la vista inicial, el dispositivo, los pasos para reproducirlo, el resultado observado y cualquier error de **Output**. Si el arrastre necesita ajuste, indica en qué vista y a qué velocidad de giro se nota. Opus revisa los hallazgos y da el visto bueno.

[Informe previo de Opus](informe_correccion_bugs_para_gpt6.md)
