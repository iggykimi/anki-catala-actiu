# Guía para contribuir a `anki-catala-actiu`

Gracias por ayudar a mejorar este mazo de **català central** para hispanohablantes.

## Reglas de oro para editar o añadir notas

1. **Català central natural y vivo:** Prioriza cómo habla la gente en el día a día manteniendo la corrección normativa del IEC.
2. **Normativa ortográfica IEC post-2016:** No uses diacríticos suprimidos (*soc*, *dona*, *venen*, *net*, *os*, *ves*, *fora*, *feu* van sin acento). Solo se mantienen los 15 diacríticos oficiales (*bé, déu, és, mà, més, món, pèl, què, sé, sí, sòl, són, té, ús, vós*). El script `scripts/validate.py` comprueba esto automáticamente.
3. **No añadas cognados triviales:** Si un hispanohablante lo entiende y escribe prácticamente igual (*problema, família, hospital*), no pertenece al mazo. Los que ya estaban llevan la etiqueta `cognat` y `tier: 3`, para que salgan al final; no se borran, porque borrarlos dejaría sin correcciones a quien ya los estudia.
4. **IDs inmutables:** Nunca cambies el campo `id` de una nota existente (se usa para generar un GUID estable en Anki y proteger el progreso FSRS de quienes ya estudian el mazo). Para notas nuevas, usa el siguiente número correlativo del módulo correspondiente.
5. **Un único hueco por Cloze:** En los módulos `cloze`, usa siempre un único `{{c1::respuesta::pista}}` por nota y asegúrate de que expandir `cloze_ca` coincide exactamente con `full_ca`.
6. **Sin duplicados:** Comprueba que no repites la misma entrada `ca` ni la misma frase de ejemplo.
7. **El ejemplo usa la palabra:** La frase de `example_ca` debe contener la respuesta de `ca` (vale una forma flexionada).
8. **La cara delantera no da la respuesta:** Ni la pista, ni el español, ni la plantilla pueden mostrar la respuesta o su género antes de contestar. La explicación va en `note`.
9. **Una sola respuesta por pregunta:** Si dos notas comparten el español, la pista de cada una tiene que distinguirlas; por ejemplo, «registro escrito; no 'tanmateix'».
10. **Etiquetas de la lista cerrada:** Usa solo las de `VALID_TAGS`, en `scripts/validate.py`. Un nombre cuyo género no coincide con el español lleva `genere`.
11. **Tier:** `1` para lo que hace falta desde el primer mes (muy frecuente o cotidiano), `2` para el resto y `3` para lo poco frecuente, lo formal y los cognados. La frecuencia orienta; decide la utilidad.

## Compatibilidad con quien ya estudia el mazo

Anki solo actualiza una nota si coinciden su identificador y su tipo. Por eso, en las notas publicadas no se puede cambiar el `id` ni el `kind`, y en `scripts/models.py` no se pueden cambiar los identificadores de modelo y de mazo, los campos, ni el nombre o el número de plantillas. `tests/test_upgrade.py` importa la v1.0.0 en un Anki real, la actualiza con tu versión y falla si alguna nota se queda sin actualizar o alguna tarjeta pierde su progreso.

Tampoco borres notas: quien ya las tiene las conserva, pero deja de recibir correcciones.

Si cambias la respuesta de una nota publicada, apúntalo en `CHANGELOG.md`. Las cifras del `README.md` tienen que coincidir con `dist/stats.json`; lo comprueba un test.

## Audio

Cada nota tiene un clip con su frase completa (`example_ca` o `full_ca`). Los clips no están en git: se publican en un zip, en una *release* propia de GitHub, y el CI los descarga al compilar una versión etiquetada. No los genera el CI porque la síntesis es aleatoria: cada ejecución daría un audio distinto que nadie ha escuchado.

Para una PR no necesitas nada de esto. Si cambias una frase, su clip deja de valer y la versión siguiente no se compila hasta que alguien lo regenere:

```bash
uv run python scripts/audio.py fetch                      # descarga los clips publicados
uv run --group audio python scripts/audio.py synthesize   # crea solo los que faltan (.cache/audio/)
uv run python scripts/audio.py pack                       # crea el zip y muestra su SHA-256
uv run python scripts/build_deck.py --require-audio       # falla si a alguna nota le falta el clip
```

Después hay que subir el zip a una *release* nueva (`audio-2`, `audio-3`...) y actualizar `PACK_URL` y `PACK_SHA256` en `scripts/audio.py`. Esa *release* no puede quedar marcada como la última, porque el enlace de descarga del README apunta a la última.

Si la voz pronuncia mal una palabra, añádela a `PRONUNCIATIONS`, en `scripts/audio.py`, con sus fonemas. Si solo ha salido mal un clip, bórralo de `.cache/audio/` y vuelve a ejecutar `synthesize`. Las frases tienen que llevar los números y las abreviaturas escritos con letras; lo comprueba un test.

El audio va dentro de campos que ya existían (`ExampleCA` en vocabulario y `Note` en los huecos), porque añadir un campo impediría actualizar las notas publicadas.

## Flujo de verificación antes de abrir PR

```bash
uv sync --python 3.11
uv run python scripts/validate.py
uv run pytest
uv run python scripts/build_deck.py
```

La primera validación descarga a `.cache/` el diccionario de Softcatalà (unos 6 MB, versión y suma SHA-256 fijadas en `scripts/lexicon.py`) para comprobar la ortografía. Si no se puede descargar, la validación falla y lo dice. El diccionario no se incluye en el mazo.
