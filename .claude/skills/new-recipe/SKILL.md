---
name: new-recipe
description: Use when the user wants to add a new recipe to this collection (e.g. "add a recipe for X", "create a new recipe", "add <dish> to the recipes"). Creates a correctly formatted recipe .yml file in the repo root following this project's conventions.
---

# New recipe

Recipes in this repo are `.yml` files in the repo root, rendered to Typst and
printed via `bin/to-typ.py` (see `bin/to-typ.py` and `template.yml`). Follow
the exact structure below so rendering doesn't break.

## Steps

1. **Filename**: lowercase, kebab-case, derived from the recipe name, umlauts
   kept as-is (e.g. `Kässpätzle` → `kässpätzle.yml`, `Gin Basil Smash` →
   `gin-basil-smash.yml`). Put the file directly in the repo root.

2. **Fields** (all required, in this order):
   ```yaml
   name: <Display Name>
   image: img/<placeholder-or-real-image>
   portions: <integer>
   ingredients:
     - <amount>; <ingredient>
     - <ingredient without amount>
   steps:
     - <step 1>
     - <step 2>
   ```

3. **Ingredients format**: `"<amount> <unit>; <ingredient name>"`, split on the
   first `;`. The amount is scaled by `bin/to-typ.py` when portions change, so:
   - Use a plain number for scalable amounts: `200 g; Quark`, `2; Eier`.
   - Unit is optional but goes right after the number: `1 EL; Öl`, `1 TL; Salz`.
   - Non-numeric amounts (`1 Prise; Salz`, `1 Handvoll; Basilikum`) are kept
     as-is (not scaled).
   - Ingredients with no separate amount are just plain text, no `;`:
     `- Eiswürfel`, `- Salz & Pfeffer`.
   - Decimal amounts use a dot: `0.5 TL; Ingwer`.

4. **Steps**: plain imperative sentences, one per list item. Don't add a
   trailing period — `bin/to-typ.py` appends one automatically if missing.
   Steps can span multiple lines in the YAML (folded), see
   `schneewittchenkuchen.yml` for an example of a long multi-line step.

5. **Image**: if the user provides/has a real photo, reference it as
   `img/<name>.jpg` (or `.png`) — filename usually matches the recipe's
   filename stem. Otherwise pick the closest-matching placeholder from
   `img/`:
   - `placeholder-auflauf.png` — casseroles/bakes (Auflauf)
   - `placeholder-bowl-salat.png` — bowls, salads
   - `placeholder-dessert.png` — desserts (not cake/pastry)
   - `placeholder-getraenk.png` — drinks
   - `placeholder-kuchen-gebaeck.png` — cakes, baked goods, cookies
   - `placeholder-nudelgericht.png` — pasta/noodle dishes
   - `placeholder-sauce-dip.png` — sauces, dips, spreads
   - `placeholder-teig.png` — doughs/bases
   If nothing fits well, ask the user which category to use rather than
   guessing.

6. **Portions**: a plausible default serving count as an integer (check a
   couple of existing recipes of the same dish type for a sensible number).

## After creating the file

Optionally verify it renders. `bin/to-typ.py` emits a document without the
preamble — bixie prepends that when printing — so a local preview has to supply
bixie's preamble and fonts itself:
```
uv run bin/to-typ.py <the-new-file>.yml | cat ~/dev/bixie/assets/typst/preamble.typ - \
  | typst compile --font-path ~/dev/bixie/assets/typst/fonts - /tmp/preview.png
```
(requires a bixie checkout at `~/dev/bixie`; skip this check if that's not available in the current environment).
