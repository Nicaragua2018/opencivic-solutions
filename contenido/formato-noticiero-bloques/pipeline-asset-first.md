# Pipeline «asset-first» para Renacer
### Lecciones del desglose de *Passport Rush* (Higgsfield Animation) aplicadas a nuestro formato

Fuente: video del canal Higgsfield Animation, en el que su equipo desglosa el pipeline completo de su corto *Passport Rush*: 5 minutos, 9 personas, 3–4 semanas, ~15.000 generaciones y ~30.000 USD en créditos.

---

## 1. Las 12 lecciones clave

1. **Primero los assets.** La calidad de las imágenes de entrada define la calidad de toda la película: si las referencias son confusas o inconsistentes, la película sale descuidada.
2. **Asset Manager.** Es un rol nuevo, propio de un pipeline con IA. Mantiene al día la lista de personajes, props y locaciones, y vigila que todo parezca de la misma película.
3. **Storyboard antes que guion** cuando hay poco diálogo. El guion planea con palabras y el storyboard planea la acción y el humor de forma visual.
4. **Triage de planos.** Los planos simples van directo a generación. Los planos con cámara, timing o posiciones precisas pasan antes por **previs en Blender**. La regla del equipo: si un plano va a necesitar 15 intentos o más, conviene hacer el blocking.
5. **Claude escribe los prompts.** Le dan a Claude la petición, las referencias y los paneles, y él adapta el prompt a cada modelo (Soul 2.0, Seedream, Nano Banana o Seedance).
6. **Hoja de personaje en video.** Son 12 s: el personaje saluda («¡Oh, hola!») y luego la cámara gira 360° a su alrededor. Le transmite al modelo la voz, la personalidad, los gestos y el turnaround, y mejora mucho la consistencia de un plano a otro.
7. **Si un modelo de imagen arruina al personaje, usa un modelo de video** (Seedance) para el cambio, por ejemplo despeinarlo con viento, y saca un frame del resultado como nueva referencia.
8. **Multitudes en una sola hoja.** Todos los personajes de fondo van en una imagen con distintas caras, edades y complexiones, acomodados como foto grupal. Para invitados idénticos basta un solo personaje de referencia.
9. **Código de colores en la previs.** Cada personaje es una forma simple de un color único (la novia blanca, el novio negro, el ninja con espada morado) para que el modelo no los confunda. La previs debe ser **simple**: solo ruta, tamaño y cámara. El aspecto final lo dan las hojas de personaje.
10. **No pongas los paneles del storyboard como referencia.** El modelo los copia dentro del plano. Describe el encuadre con palabras.
11. **Una generación da varios planos.** Eligen el mejor plano de cada toma y los combinan en el montaje. Quien genera también edita su secuencia: es un **director de generación**.
12. **Las voces generadas suenan a IA.** Por eso hay que hacer las voces aparte con un TTS de calidad (nosotros ya usamos El Faraón + Luisa/Daniela en ElevenLabs) y dejar los efectos al diseño sonoro.

---

## 2. Qué copiamos y qué no

| Lo de *Passport Rush* | En Renacer |
|---|---|
| 30.000 USD en créditos | ❌ No es viable. Nuestro presupuesto es casi cero, así que la IA se reserva para planos que de verdad la necesitan. |
| Todo generado con video IA | ✅ Modelo **híbrido**: la mayoría de planos se animan con código (canvas + Playwright + ffmpeg, como el intro) y son **gratis**. La IA solo se usa en planos «héroe». |
| Previs en Blender | ✅ Ya tenemos el skill `universo-figuras-bloque` con Blender: sirve para previs **y** para render final en estilo bloques. |
| Hojas de personaje en video | ✅ Una por presentador: es lo que más consistencia aporta. |
| Voces de la generación | ❌ Voces de ElevenLabs aparte, mezcladas por nosotros. |
| Claude como redactor de prompts | ✅ Lo hago yo directamente en esta sesión. |

**Nota de estilo:** nuestros personajes son **figuras de bloques originales**, no personajes ni marcas de Roblox. No usamos su logo, su nombre ni sus assets en el video monetizado.

---

## 3. Lista de assets — episodio «De las remesas a la productividad»

### Personajes
| ID | Asset | Tipo | Notas |
|---|---|---|---|
| P1 | **El Faraón** (presentador) | Hoja imagen + **hoja video 12 s** | Traje azul Renacer, voz El Faraón. |
| P2 | **Corresponsal** (ella) | Hoja imagen + **hoja video 12 s** | Ropa de campo y micrófono amarillo. Una variante con sombrero para Matagalpa. |
| P3 | Multitud de la fila de remesas | Hoja grupal (foto de grupo) | Distintas edades, mochilas, celulares. |
| P4 | Cooperativistas de Matagalpa | Hoja grupal | Sombreros, sacos de café. |
| P5 | Comerciantes del Mercado Oriental | Hoja grupal | Una de ellas con celular vendiendo por WhatsApp. |
| P6 | Freelancer de Estelí | Hoja imagen | Laptop, casa sencilla. |
| P7 | Figuras de los cuatro países (Singapur, Irlanda, Japón, Taiwán) | 1 hoja grupal | Ropa de época genérica, sin rostros reales. |

### Props
| ID | Asset | Notas |
|---|---|---|
| R1 | **Escalera de 3 bloques** (amarillo FUTURO, azul CONFIANZA, rojo VISIBILIDAD) | Ancla visual del episodio. Mejor hacerla **en código**: es gratis y queda exacta. |
| R2 | Contador de billetes de bloques | Gancho inicial. En código. |
| R3 | Sacos de café por calidad | Para la cooperativa. |
| R4 | Celular con íconos (tienda, laptop, IA, moneda) | En código, sobre la escena. |
| R5 | Barco de bloques, chip, isla, campo de arroz | Viñetas de país. |

### Locaciones (estilo «Roblox de día» + acuarela suave, como el intro)
| ID | Locación | Vista |
|---|---|---|
| L1 | Estudio Renacer | Ya existe (`estudio.jpg`). |
| L2 | Agencia de remesas, Managua | Calle con fila larga, vista lateral con profundidad. |
| L3 | Cooperativa cafetalera, Matagalpa | Beneficio de café entre montañas verdes. |
| L4 | Puerto de Corinto | Grúas, contenedores y barco, con mucha profundidad. |
| L5 | Mercado Oriental | Pasillo de puestos con toldos de colores. |
| L6–L9 | Viñetas: Singapur 1965, Irlanda 1950, Japón 1945→1968, Taiwán (arroz → chips) | Una imagen cada una, vista amplia. |

---

## 4. Triage de planos

| Tipo | Cuántos | Herramienta | Costo |
|---|---|---|---|
| **A. Animación por código**: escalera, gráficos, contador, mapas, etiquetas, transiciones, viñetas con Ken Burns | ~70 % | Canvas + Playwright + ffmpeg (como el intro) | **0** |
| **B. Imagen IA + movimiento por código**: locaciones y personajes sobre fondos, con parallax | ~20 % | Soul 2.0 / Seedream → animación propia | Créditos de imagen (bajo) |
| **C. Video IA «héroe»**: el saludo del Faraón, la corresponsal señalando el puerto, la cooperativa trabajando | ~10 % (6–8 planos) | Seedance 2.5 / Kling con hojas de video | Créditos de video (medio) |
| **D. Previs en Blender**: solo si un plano C necesita cámara o ruta exacta (por ejemplo, el vuelo sobre Corinto) | 0–2 | Blender, figuras de colores | 0 + video IA |

---

## 5. Orden de trabajo

1. **Storyboard rápido** del episodio, con paneles simples generados por código: es gratis y sirve para revisar el ritmo.
2. **Assets P1 y P2** (hojas de imagen) → hojas en video de 12 s. Es el paso que da consistencia a todo lo demás.
3. **Locaciones L2–L5** con un prompt por cada una, buscando profundidad clara y el mismo estilo.
4. **Hojas grupales** P3–P5 y P7.
5. **Locución** completa con ElevenLabs (El Faraón + voz femenina). El montaje se ajusta al tiempo de la voz.
6. **Planos A** por código, sincronizados con la voz.
7. **Planos C** con IA, generando lotes y eligiendo el mejor plano de cada toma.
8. **Montaje**, corrección de color y mezcla: música propia, *pops* de la escalera, ducking.
9. **Shorts derivados**, recortados del máster.

---

## 6. Presupuesto estimado (a confirmar con cotización antes de gastar)

- **Voces:** ~1.450 palabras ≈ 9.000 caracteres. El plan Creator de ElevenLabs alcanza (quedan ~40.000 este mes).
- **Imágenes (assets):** ~20–30 generaciones en Higgsfield/Soul. Se cotiza con `estimate` antes.
- **Video IA:** 6–8 planos héroe × 2–3 intentos ≈ 15–25 generaciones. Es la parte más cara, así que se cotiza y se aprueba plano por plano.
- **Todo lo demás:** código propio, sin costo.
