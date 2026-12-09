# Guía para contribuir a `anki-catala-actiu`

Gracias por ayudar a mejorar este mazo de **català central** para hispanohablantes.

## Reglas de oro para editar o añadir notas

1. **Català central natural y vivo:** Prioriza cómo habla la gente en el día a día manteniendo la corrección normativa del IEC.
2. **Normativa ortográfica IEC post-2016:** No uses diacríticos suprimidos (*soc*, *dona*, *venen*, *net*, *os*, *ves*, *fora*, *feu* van sin acento). Solo se mantienen los 15 diacríticos oficiales (*bé, déu, és, mà, més, món, pèl, què, sé, sí, sòl, són, té, ús, vós*). El script `scripts/validate.py` comprueba esto automáticamente.
3. **No añadas cognados triviales:** Si un hispanohablante lo entiende y escribe prácticamente igual (*problema, família, hospital*), no pertenece al mazo.
4. **IDs inmutables:** Nunca cambies el campo `id` de una nota existente (se usa para generar un GUID estable en Anki y proteger el progreso FSRS de quienes ya estudian el mazo). Para notas nuevas, usa el siguiente número correlativo del módulo correspondiente.
5. **Un único hueco por Cloze:** En los módulos `cloze`, usa siempre un único `{{c1::respuesta::pista}}` por nota y asegúrate de que expandir `cloze_ca` coincide exactamente con `full_ca`.
6. **Sin duplicados:** Comprueba que no repites la misma entrada `ca` ni la misma frase de ejemplo.

## Flujo de verificación antes de abrir PR

```bash
uv sync --python 3.11
uv run python scripts/validate.py
uv run pytest
uv run python scripts/build_deck.py
```
