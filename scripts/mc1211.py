"""What Minecraft 1.21.1 reads differently from 1.21.11, in one place (this file is the 1.21.1 branch's own).

The generators are written for 1.21.11 and say what they mean in its formats; every file they write goes through
convert() here on its way to disk (gen_blocks.write, gen_data.write, art._write, catalogue's recipes), which puts it
the way this line of the game reads it:

  an item's definition    1.21.11 keeps one in assets/<ns>/items/<id>.json, naming the model the item wears. 1.21.1
                          has no such file: the item wears assets/<ns>/models/item/<id>.json. So a definition that
                          names another model is written as that item model, with the named one as its parent; one
                          that names the item's own model is not written at all (the model is already the file).
  a glowing model face    "light_emission" on an element (the game's, 1.21.2+) is NeoForge's "neoforge_data"
                          {"block_light", "sky_light"} here.
  a recipe's ingredients  a plain name ("minecraft:glass", "#minecraft:planks") is {"item": ...} or {"tag": ...}.
  a painting              has no title or author in its file: they are language keys (scripts/paintings.py writes
                          them on this branch).

recipe_back() is the other way about, for catalogue.py, which checks recipes other scripts have already written.
"""
import os
import re

RESOURCE_PACK_FORMAT = 34  # 1.21.1's


def _ingredient(v):
    if isinstance(v, str):
        return {"tag": v[1:]} if v.startswith("#") else {"item": v}
    if isinstance(v, list):
        return [_ingredient(x) for x in v]
    return v


def _plain(v):
    if isinstance(v, dict) and set(v) == {"item"}:
        return v["item"]
    if isinstance(v, dict) and set(v) == {"tag"}:
        return "#" + v["tag"]
    if isinstance(v, list):
        return [_plain(x) for x in v]
    return v


def _recipe(obj, each):
    out = dict(obj)
    if isinstance(out.get("key"), dict):
        out["key"] = {k: each(v) for k, v in out["key"].items()}
    if isinstance(out.get("ingredients"), list):
        out["ingredients"] = [each(v) for v in out["ingredients"]]
    for one in ("ingredient", "base", "addition", "template"):
        if one in out:
            out[one] = each(out[one])
    return out


def recipe(obj):
    """A recipe as 1.21.1 reads it."""
    return _recipe(obj, _ingredient)


def recipe_back(obj):
    """A recipe read back from this branch's files, as the generators write one."""
    return _recipe(obj, _plain)


def _model(obj):
    if not isinstance(obj, dict) or not isinstance(obj.get("elements"), list):
        return obj
    out = dict(obj)
    elements = []
    for e in out["elements"]:
        if isinstance(e, dict) and "light_emission" in e:
            e = dict(e)
            glow = e.pop("light_emission")
            e["neoforge_data"] = {"block_light": glow, "sky_light": glow}
        elements.append(e)
    out["elements"] = elements
    return out


def convert(path, obj):
    """Where a file goes and what goes in it on 1.21.1: (path, object), or None for a file this line does not have."""
    where = path.replace(os.sep, "/")
    if isinstance(obj, str):
        return path, obj
    m = re.search(r"/assets/([^/]+)/items/([^/]+)\.json$", where)
    if m:
        namespace, item = m.groups()
        model = obj.get("model", {})
        if model.get("type") != "minecraft:model":
            raise ValueError(f"{path}: an item definition of type {model.get('type')} has no 1.21.1 form; write its "
                             f"models/item file in the script (see creatures.py's hover cars)")
        if model["model"] == f"{namespace}:item/{item}":
            return None
        return os.path.join(os.path.dirname(os.path.dirname(path)), "models", "item", item + ".json"), {"parent": model["model"]}
    if "/models/" in where and where.endswith(".json"):
        return path, _model(obj)
    if re.search(r"/data/[^/]+/recipe/[^/]+\.json$", where):
        return path, recipe(obj)
    if re.search(r"/data/[^/]+/painting_variant/[^/]+\.json$", where):
        return path, {k: v for k, v in obj.items() if k not in ("title", "author")}
    return path, obj
