# Català Actiu · Mazo de Anki para aprender catalán desde el español

Practica catalán central con 1.208 tarjetas de Anki. Si ya entiendes el catalán al leerlo pero te cuesta hablar, prueba a decir cada respuesta en voz alta antes de girar la tarjeta. El mazo trabaja verbos, pronombres débiles y expresiones que suelen traducirse mal del castellano.

[Descargar el mazo (.apkg)](https://github.com/iggykimi/anki-catala-actiu/releases/download/v1.0.0/catala-actiu-es-ca.apkg) · [Ver en AnkiWeb](https://ankiweb.net/shared/info/1059223568)

- **870 notas curadas → 1.208 tarjetas**
- **Sin audio ni florituras pesadas:** archivo `.apkg` ligero (~516 KB) pensado para repasar **10–15 minutos al día en voz alta**.
- **Normativa IEC post-2016:** validado automáticamente con linter ortográfico (solo los 15 diacríticos vigentes).
- **GUIDs estables:** puedes actualizar a futuras versiones del mazo sin perder tu historial de repaso.

---

## Descarga rápida

- **AnkiWeb (mazo compartido oficial):** https://ankiweb.net/shared/info/1059223568
- **GitHub Releases:** ve a [**Releases**](https://github.com/iggykimi/anki-catala-actiu/releases) y descarga el archivo **`catala-actiu-es-ca.apkg`** de la última versión (`v1.0.0`).

---

## Por qué está diseñado así (Base pedagógica)

1. **Filtro "Delta" (Paul Nation / De Groot / Ringbom):** Como hispanohablante, ya entiendes de forma pasiva cerca de la mitad del vocabulario catalán por cognados transparentes (*família, problema, hospital*). Este mazo **purga esos cognados triviales** y concentra tus repasos diarios en el léxico opaco, los falsos amigos, el catalán coloquial real, los verbos irregulares y los *pronoms febles*.
2. **Dirección híbrida (Mondria & Wiersma, 2004; Webb, 2005/2008; Nakata, 2016; Schneider, Healy & Bourne, 2002):**
   - **Producción (`ES → CA`):** 362 notas enfocadas en activar la forma real en catalán (recuerdo en voz alta, sin caja de escritura lenta).
   - **Bidireccional escalonado (`CA → ES` primero, `ES → CA` al día siguiente):** 338 notas para vocabulario opaco, falsos amigos y expresiones coloquiales.
   - **Cloze contextual (`Gramàtica i Verbs`):** 170 notas con **un único hueco atómico por tarjeta** (principio de información mínima de Wozniak), nunca tablas de conjugación memorizadas de memoria.
3. **Intercalado anti-interferencia (Tinkham, 1993/97; Waring, 1997; Nation, 2000):** Un **único mazo maestro** con etiquetas jerárquicas (`tags`). Las tarjetas vienen intercaladas de fábrica por prioridad (`tier 1 → 2 → 3`) mezclando escenarios distintos, falsos amigos, expresiones de calle y gramática para evitar la interferencia semántica.

---

## Qué incluye el mazo (v1.0.0)

| Módulo | Notas | Tarjetas | Enfoque principal |
| :--- | :---: | :---: | :--- |
| `01` Casa i vida quotidiana | 65 | 95 | Hogar, rutinas y vocabulario opaco diario |
| `02` Menjar, cuina i mercat | 65 | 87 | Comidas, alimentos, cocina y pedir en bares |
| `03` Ciutat, botigues i transport | 60 | 81 | Moverse, tiendas, vivienda y calle |
| `04` Feina, estudis, diners i tecnologia | 60 | 78 | Trabajo, dinero, estudios e informática |
| `05` Temps, clima, natura i viatges | 60 | 80 | Clima, horas/épocas, naturaleza y viajes |
| `06` Cos, salut i roba | 60 | 79 | Cuerpo, síntomas cotidianos y vestimenta |
| `07` Gent, família, caràcter i emocions | 65 | 88 | Familia, personalidad y estados de ánimo |
| `08` Verbs essencials (vocabulari delta) | 70 | 95 | Verbos frecuentes con raíz o uso distinto |
| `09` Connectors, adverbis i quantificadors | 60 | 85 | *Gaire, gens, força, massa, tot i que, tanmateix...* |
| `10` Falsos amics i trampes del castellà | 65 | 130 | *Cama, got, suc, llevar-se, trigar, haver de, gènere...* |
| `11` Català col·loquial, reaccions i modismes | 70 | 140 | Expresiones vivas de calle (*que vagi bé, quin pal, tant se val...*) |
| `12` Verbs conjugats en context (Cloze) | 90 | 90 | *Passat perifràstic*, presentes, imperfecto, futuro, imperativo, subjuntivo |
| `13` Pronoms febles, preposicions i diacrítics (Cloze) | 80 | 80 | *En, hi, ho*, combinaciones frecuentes, *per/per a*, 15 diacríticos IEC 2016 |
| **Total** | **870** | **1.208** | **Català central normativo y vivo** |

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
   - Esto estabiliza la carga en unos **70–90 repasos/día (~10–15 minutos)** y te permite completar todo el mazo en unos **4 meses**.
5. **Estudia en voz alta:** Pronuncia siempre la respuesta en catalán antes de girar la tarjeta (especialmente vocales neutras *a/e* átonas, *o* átona como *u*, y *l·l / ny / ç*).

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

---

## Contribuir

¡Las Pull Requests para corregir matices, añadir ejemplos más naturales o ampliar notas son muy bienvenidas! Lee [CONTRIBUTING.md](CONTRIBUTING.md) antes de editar `data/*.yaml`.

## Licencia

- Código, scripts y plantillas HTML/CSS: **MIT License** (ver [LICENSE](LICENSE)).
- Contenido lingüístico (`data/*.yaml` y `.apkg`): **CC BY-SA 4.0** (ver [LICENSE](LICENSE)).
