# Català Actiu · Mazo de Anki para aprender catalán desde el español

Practica catalán central con 1.487 tarjetas de Anki. Si ya entiendes el catalán al leerlo pero te cuesta hablar, prueba a decir cada respuesta en voz alta antes de girar la tarjeta. El mazo trabaja verbos, pronombres débiles y expresiones que suelen traducirse mal del castellano.

[Descargar el mazo (.apkg)](https://github.com/iggykimi/anki-catala-actiu/releases/latest/download/catala-actiu-es-ca.apkg) · [Ver en AnkiWeb](https://ankiweb.net/shared/info/1059223568)

- **1.042 notas → 1.487 tarjetas**
- **Audio en todas las notas:** al girar la tarjeta oyes la frase de ejemplo completa, leída por una voz sintética en catalán central. La cara delantera no suena nunca.
- **Repasos cortos:** pensado para **10–15 minutos al día en voz alta**. El archivo `.apkg` ocupa unos 15 MB.
- **Normativa IEC post-2016:** cada cambio pasa por el diccionario de Softcatalà y por una lista de acentos suprimidos (solo quedan los 15 diacríticos vigentes).
- **GUIDs estables:** puedes actualizar sin perder tu historial de repaso. Lee antes [Actualizar desde una versión anterior](#actualizar-desde-una-versión-anterior).

---

## Descarga rápida

- **AnkiWeb (mazo compartido oficial):** https://ankiweb.net/shared/info/1059223568
- **GitHub Releases:** ve a [**Releases**](https://github.com/iggykimi/anki-catala-actiu/releases) y descarga el archivo **`catala-actiu-es-ca.apkg`** de la última versión.

---

## Por qué está diseñado así (Base pedagógica)

1. **Filtro "Delta" (Paul Nation / De Groot / Ringbom):** Como hispanohablante, ya entiendes sin estudiarlos muchos cognados transparentes (*família, problema, hospital*). Este mazo **los evita, y deja para el final los 95 que quedan** (etiqueta `cognat`), y concentra tus repasos diarios en el léxico opaco, los falsos amigos, el catalán coloquial real, los verbos irregulares y los *pronoms febles*.
2. **Dirección híbrida (Mondria & Wiersma, 2004; Webb, 2005/2008; Nakata, 2016; Schneider, Healy & Bourne, 2002):**
   - **Producción (`ES → CA`):** 366 notas enfocadas en activar la forma real en catalán (recuerdo en voz alta, sin caja de escritura lenta).
   - **Bidireccional escalonado (`CA → ES` primero, `ES → CA` al día siguiente):** 445 notas para vocabulario opaco, falsos amigos y expresiones coloquiales.
   - **Cloze contextual (`Gramàtica i Verbs`):** 231 notas con **un único hueco atómico por tarjeta** (principio de información mínima de Wozniak), nunca tablas de conjugación memorizadas de memoria.
3. **Intercalado anti-interferencia (Tinkham, 1993/97; Waring, 1997; Nation, 2000):** Un **único mazo maestro** con etiquetas jerárquicas (`tags`). Las tarjetas vienen intercaladas de fábrica por prioridad (`tier 1 → 2 → 3`, según frecuencia y utilidad) mezclando escenarios distintos, falsos amigos, expresiones de calle y gramática para evitar la interferencia semántica.

---

## Qué incluye el mazo (v1.2.0)

| Módulo | Notas | Tarjetas | Enfoque principal |
| :--- | :---: | :---: | :--- |
| `01` Casa i vida quotidiana | 74 | 111 | Hogar, rutinas y vocabulario opaco diario |
| `02` Menjar, cuina i mercat | 72 | 100 | Comidas, alimentos, cocina y pedir en bares |
| `03` Ciutat, botigues i transport | 67 | 95 | Moverse, tiendas, vivienda y calle |
| `04` Feina, estudis, diners i tecnologia | 62 | 82 | Trabajo, dinero, estudios e informática |
| `05` Temps, clima, natura i viatges | 73 | 106 | Clima, horas/épocas, naturaleza y viajes |
| `06` Cos, salut i roba | 67 | 93 | Cuerpo, síntomas cotidianos y vestimenta |
| `07` Gent, família, caràcter i emocions | 83 | 124 | Familia, personalidad y estados de ánimo |
| `08` Verbs essencials (vocabulari delta) | 85 | 124 | Verbos frecuentes con raíz o uso distinto |
| `09` Connectors, adverbis i quantificadors | 71 | 107 | *Gaire, gens, força, massa, tot i que, tanmateix...* |
| `10` Falsos amics i trampes del castellà | 84 | 168 | *Cama, got, suc, estimar, vaga, nom / nombre, llevar-se, trigar, gènere...* |
| `11` Català col·loquial, reaccions i modismes | 73 | 146 | Expresiones vivas de calle (*que vagi bé, quin pal, tant se val...*) |
| `12` Verbs conjugats en context (Cloze) | 114 | 114 | *Passat perifràstic*, presentes, imperfecto, pluscuamperfecto, futuro, imperativo (también negativo), subjuntivo, *deure / haver de* + infinitivo |
| `13` Pronoms febles, preposicions i diacrítics (Cloze) | 117 | 117 | *En, hi, ho*, combinaciones (*me'l, l'hi, els el, n'hi*), relativos con preposición, *per / per a*, *si no / sinó*, *hi ha / hi és*, 15 diacríticos IEC 2016 |
| **Total** | **1.042** | **1.487** | **Català central normativo y vivo** |

---

## Configuración recomendada en Anki (muy importante)

1. **Importa el mazo:** Abre Anki y haz doble clic en `catala-actiu-es-ca.apkg` (o *Archivo → Importar*).
2. **Activa FSRS (algoritmo moderno):**
   - Entra en la rueda dentada del mazo → *Opciones*.
   - Activa **FSRS**.
   - Deja **Retención deseada (*Desired Retention*)** en **`0.90`**.
3. **Activa la ocultación de tarjetas hermanas (*Bury Siblings*):**
   - En *Opciones → Ocultar (Burying)*, activa:
     - **Ocultar tarjetas nuevas relacionadas (*Bury new siblings*)** ✅
     - **Ocultar repasos relacionados (*Bury review siblings*)** ✅
   - *Por qué:* Las notas bidireccionales están ordenadas con **Reconocimiento (`CA→ES`) como Tarjeta 1** y **Producción (`ES→CA`) como Tarjeta 2**. Con esta opción activada, siempre ves primero el catalán y al día siguiente te toca producirlo desde el español, sin "chivarte" la respuesta el mismo día.
4. **Ritmo diario sostenible:**
   - Configura **Tarjetas nuevas/día = `10`** (y límite de repasos diarios alto, p. ej. `200`).
   - Esto estabiliza la carga en unos **70–90 repasos/día (~10–15 minutos)** y te permite completar todo el mazo en unos **5 meses**.
5. **Estudia en voz alta:** Pronuncia siempre la respuesta en catalán antes de girar la tarjeta (especialmente vocales neutras *a/e* átonas, *o* átona como *u*, y *l·l / ny / ç*). Después compárala con el audio.
6. **Si no quieres que suene solo:** en las *Opciones* del mazo, apartado de audio, activa la opción de no reproducirlo automáticamente. El botón de la frase sigue funcionando.

---

## Actualizar desde una versión anterior

Importa el `.apkg` nuevo encima del mazo que ya tienes. Comprobado con Anki 26.11, de la v1.0.0 y de la v1.1.0 a la v1.2.0:

- **Se conserva** el progreso de todas tus tarjetas: intervalos, repasos y fechas.
- **Se actualizan** todas las notas que ya tenías, que pasan a tener audio. Si vienes de la v1.0.0, se añaden 172 nuevas, que salen después de las que aún no habías visto; las antiguas no cambian de orden.
- **Se pierde lo que hayas cambiado tú en una nota**: los textos que editaste y las etiquetas personales que le pusiste se sustituyen por los del mazo. Si quieres guardarlos, haz antes una copia (*Archivo → Exportar*).

Todos los cambios, incluidas las 19 respuestas corregidas, están en el [CHANGELOG](CHANGELOG.md).

---

## Compilar y validar en local (Deck-as-Code)

Requisitos: [uv](https://docs.astral.sh/uv/) (Python 3.11+).

```bash
# 1. Instalar dependencias en entorno virtual local
uv sync --python 3.11

# 2. Validar esquema YAML, duplicados, atomicidad Cloze y ortografía IEC post-2016
uv run python scripts/validate.py

# 3. Ejecutar tests automatizados
uv run pytest

# 4. Compilar dist/catala-actiu-es-ca.apkg
uv run python scripts/build_deck.py
```

Sin los clips de voz, el mazo se compila igual, pero sin audio. Para incluirlo, consulta [CONTRIBUTING.md](CONTRIBUTING.md#audio).

---

## Contribuir

¡Las Pull Requests para corregir matices, añadir ejemplos más naturales o ampliar notas son muy bienvenidas! Lee [CONTRIBUTING.md](CONTRIBUTING.md) antes de editar `data/*.yaml`.

## Fuentes

- **Gramática:** [Gramàtica essencial de la llengua catalana](https://geiec.iec.cat/) (IEC), [Llibre d'estil de la Universitat de Barcelona](https://www.ub.edu/llibre-estil/) y [DIEC2](https://dlc.iec.cat/). La fuente de cada regla de los huecos nuevos está anotada en `data/12…yaml` y `data/13…yaml`.
- **Ortografía:** diccionario de [Softcatalà](https://github.com/Softcatala/catalan-dict-tools). Se usa para validar y no se incluye en el mazo.
- **Frecuencia:** lista catalana de [FrequencyWords](https://github.com/hermitdave/FrequencyWords) de Hermit Dave (CC BY-SA 4.0), hecha con subtítulos de OpenSubtitles. Orientó la prioridad y la elección de palabras; no se incluye en el mazo.
- **Audio:** voz `upc_ona` de [Piper](https://github.com/OHF-Voice/piper1-gpl), entrenada con el corpus [Festcat](https://huggingface.co/datasets/projecte-aina/festcat_trimmed_denoised) de la Universitat Politècnica de Catalunya (CC BY-SA 3.0 ES) a partir de un modelo inglés hecho con [Hi-Fi TTS](https://www.openslr.org/109/) (CC BY 4.0). Es una voz sintética y puede pronunciar mal alguna palabra.
- **Sin revisión nativa:** ninguna persona nativa ha revisado todavía el mazo entero ni sus audios. Si algo te suena raro, abre una *issue*.

## Licencia

- Código, scripts y plantillas HTML/CSS: **MIT License** (ver [LICENSE](LICENSE)).
- Contenido lingüístico (`data/*.yaml` y `.apkg`) y audios: **CC BY-SA 4.0** (ver [LICENSE](LICENSE)).
