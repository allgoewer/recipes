#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import base64
import sys
import yaml
import jinja2

TEMPLATE = jinja2.Template("""
#set text(lang: "de")
#set document(title: [{{ recipe.name }}])

#show: recipe.with(
  portions: {{ portions }},
  {%- if image %}
  img: image(base64.decode("{{ image }}")),
  {%- endif %}
  ingredients: (
    {%- for ingredient in recipe.ingredients %}
    [{{ ingredient[0] }}], [{{ ingredient[1] }}],
    {%- endfor %}
  )
)

{% for step in recipe.steps %}
+ {{ step }}
{% endfor %}
""")


def encoded_image(path: str | None) -> str | None:
    """typst jobs reach bixie without sidecar files, so the image travels
    inside the document as base64."""
    if not path:
        return None

    try:
        with open(path, "rb") as f:
            return base64.b64encode(f.read()).decode("ascii")
    except OSError as e:
        print(f"skipping image: {e}", file=sys.stderr)
        return None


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

    return amount, ingredient


if __name__ == "__main__":
    with open(sys.argv[1], "r") as f:
        recipe = yaml.safe_load(f)

    try:
        portions = int(sys.argv[2])
    except IndexError:
        portions = recipe["portions"]

    recipe["steps"] = [terminate_sentence(s) for s in recipe["steps"]]
    recipe["ingredients"] = [scale_ingredient(i, portions / recipe["portions"])
                             for i in recipe["ingredients"]]

    print(TEMPLATE.render(portions=portions, recipe=recipe,
                          image=encoded_image(recipe.get("image"))))
