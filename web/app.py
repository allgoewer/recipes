#!/usr/bin/env python3
import subprocess
from pathlib import Path

import yaml
from flask import Flask, abort, flash, redirect, render_template, request, send_from_directory, url_for

REPO_ROOT = Path(__file__).resolve().parent.parent
IMG_DIR = REPO_ROOT / "img"
MIN_PORTIONS = 1
MAX_PORTIONS = 50

app = Flask(__name__)
app.secret_key = "recipes-web"


def terminate_sentence(sentence: str) -> str:
    if sentence.endswith("."):
        return sentence
    else:
        return sentence + "."


def scaled(f: float) -> float | int:
    after_comma = f % 1.0
    return f if after_comma > 0.2 and after_comma < 0.8 else round(f)


def scale_ingredient(ingredient: str, scale: float = 1.0) -> tuple[str, str]:
    ingredients = ingredient.split(";", maxsplit=1)
    if len(ingredients) == 1:
        return "", ingredients[0].strip()

    amount, ingredient = ingredients
    amount = amount.strip()
    ingredient = ingredient.strip()

    amount = amount.split(maxsplit=1)
    if len(amount) == 1:
        try:
            amount = float(amount[0])
            return f"{scaled(amount * scale)}", ingredient
        except ValueError:
            return amount[0], ingredient
    else:
        try:
            count = float(amount[0])
            unit = amount[1]
            return f"{scaled(count * scale)} {unit}", ingredient
        except ValueError:
            return f"{amount[0]} {amount[1]}", ingredient


def recipe_slugs() -> set[str]:
    return {p.stem for p in REPO_ROOT.glob("*.yml")} - {"template"}


def load_recipe(slug: str) -> dict:
    if slug not in recipe_slugs():
        abort(404)
    with open(REPO_ROOT / f"{slug}.yml", "r") as f:
        return yaml.safe_load(f)


def parse_portions(value: str | None, native_portions: int) -> int:
    try:
        portions = int(value)
    except (TypeError, ValueError):
        return native_portions
    return max(MIN_PORTIONS, min(MAX_PORTIONS, portions))


def image_url(recipe: dict) -> str | None:
    image = recipe.get("image")
    if not image:
        return None
    return url_for("img", filename=image.removeprefix("img/"))


@app.route("/")
def index():
    recipes = []
    for slug in sorted(recipe_slugs()):
        with open(REPO_ROOT / f"{slug}.yml", "r") as f:
            data = yaml.safe_load(f)
        ingredient_names = [scale_ingredient(i)[1] for i in data.get("ingredients", [])]
        search = " ".join([data["name"], *ingredient_names]).lower()
        recipes.append(
            {"slug": slug, "name": data["name"], "image_url": image_url(data), "search": search}
        )
    recipes.sort(key=lambda r: r["name"])
    return render_template("index.html", recipes=recipes)


@app.route("/recipe/<slug>")
def recipe_detail(slug):
    recipe = load_recipe(slug)
    portions = parse_portions(request.args.get("portions"), recipe["portions"])
    scale = portions / recipe["portions"]

    ingredients = [scale_ingredient(i, scale) for i in recipe["ingredients"]]
    steps = [terminate_sentence(s) for s in recipe["steps"]]

    return render_template(
        "recipe.html",
        slug=slug,
        recipe=recipe,
        image_url=image_url(recipe),
        portions=portions,
        ingredients=ingredients,
        steps=steps,
    )


@app.route("/recipe/<slug>/print", methods=["POST"])
def recipe_print(slug):
    recipe = load_recipe(slug)
    portions = parse_portions(request.form.get("portions"), recipe["portions"])

    try:
        subprocess.run(
            f'bin/to-typ.py "{slug}.yml" {portions} | bin/bix-print',
            shell=True,
            cwd=REPO_ROOT,
            check=True,
            capture_output=True,
            text=True,
            timeout=30,
        )
        flash(f"{recipe['name']} wird gedruckt ({portions} Portionen).", "success")
    except subprocess.CalledProcessError as e:
        # curl --fail-with-body writes bixie's error text to stdout.
        flash(f"Drucken fehlgeschlagen: {e.stdout or e.stderr}", "error")
    except subprocess.TimeoutExpired:
        flash("Drucken fehlgeschlagen: Zeitüberschreitung.", "error")

    return redirect(url_for("recipe_detail", slug=slug))


@app.route("/img/<path:filename>")
def img(filename):
    return send_from_directory(IMG_DIR, filename)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
