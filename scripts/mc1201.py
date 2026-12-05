"""What Minecraft 1.20.1 (Forge 47) reads differently from 1.21.11, in one place (this file is the 1.20.1 branch's own;
the 1.21.1 branch's is mc1201.py, which this grew from).

The generators are written for 1.21.11 and say what they mean in its formats; every file they write goes through
convert() here on its way to disk (gen_blocks.write, gen_data.write, art._write, catalogue's recipes), which puts it
where and how this line of the game reads it:

  folders                 1.21 renamed a datapack's folders to the registry's own names; 1.20.1 has the old ones:
                          recipes/, advancements/, loot_tables/, structures/, tags/blocks/, tags/items/,
                          tags/entity_types/, tags/fluids/.
  an item's definition    1.21.11 keeps one in assets/<ns>/items/<id>.json, naming the model the item wears. 1.20.1
                          has no such file: the item wears assets/<ns>/models/item/<id>.json. So a definition that
                          names another model is written as that item model, with the named one as its parent; one
                          that names the item's own model is not written at all (the model is already the file).
  a glowing model face    "light_emission" on an element (the game's, 1.21.2+) is Forge's "forge_data"
                          {"block_light", "sky_light"} here.
  a recipe's ingredients  a plain name ("minecraft:glass", "#minecraft:planks") is {"item": ...} or {"tag": ...}.
  a recipe's result       {"id", "count", "components"} is {"item", "count", "nbt"} (Forge reads "nbt"); a
                          stonecutting result is the item's name and a "count" beside it.
  an advancement's items  {"items": "x"} or "#tag" is {"items": ["x"]} or {"tag": "tag"}.
  a loot function         copy_components / set_components of the mod's data are copy_nbt / set_nbt of the tag the
                          Java keeps it in (COMPONENT_NBT below).
  a big multipart         is baked once PER STATE here, every part each time (1.21.4+ bakes it once): past
                          MULTIPART_LIMIT state-part bakes it becomes variants over Forge composite models (the
                          neon signs ran a 1.21.1 client out of memory at 6.7 GB; the same bake is on this line).
  a painting              is not data on this line: paintings.py writes CyberPaintings.java (registered in code), and
                          the variant files are not written.

recipe_back() is the other way about, for catalogue.py, which checks recipes other scripts have already written.
"""
import os
import re

RESOURCE_PACK_FORMAT = 15  # 1.20.1's
DATA_PACK_FORMAT = 15

FOLDERS = [
    ("recipe", "recipes"), ("advancement", "advancements"), ("loot_table", "loot_tables"), ("structure", "structures"),
    ("tags/block", "tags/blocks"), ("tags/item", "tags/items"), ("tags/entity_type", "tags/entity_types"),
    ("tags/fluid", "tags/fluids"),
]

# A data component of the mod's, and where the Java keeps the same thing in an item's tag on this line.
COMPONENT_NBT = {
    "cityworld_cyberpunk:shown": "BlockEntityTag.shown",         # HoloBlocks.shown: the block a hologram shows
    "minecraft:entity_data": "EntityTag",                        # a spawn egg's (a hover car's) entity
}


def data_path(path):
    """A 1.21 datapack path as 1.20.1 has it (the file itself unchanged)."""
    where = path.replace(os.sep, "/")
    m = re.search(r"/data/[^/]+/", where)
    if not m:
        return path
    head, rest = where[:m.end()], where[m.end():]
    for new, old in FOLDERS:
        if rest == new or rest.startswith(new + "/"):
            return head + old + rest[len(new):]
    return path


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


def _nbt_of(components):
    """A result's components as the item tag this line keeps them in."""
    tag = {}
    for key, value in components.items():
        where = COMPONENT_NBT.get(key)
        if where is None:
            raise ValueError(f"no 1.20.1 form for the component {key}: add it to mc1201.COMPONENT_NBT")
        node = tag
        parts = where.split(".")
        for p in parts[:-1]:
            node = node.setdefault(p, {})
        node[parts[-1]] = value
    return tag


def _result(out):
    r = out.get("result")
    if out.get("type") == "minecraft:stonecutting" and isinstance(r, dict):
        out["result"] = r.get("id", r.get("item"))
        out["count"] = r.get("count", 1)
        return out
    if out.get("type") in ("minecraft:smelting", "minecraft:blasting", "minecraft:smoking", "minecraft:campfire_cooking") \
            and isinstance(r, dict):
        out["result"] = r.get("id", r.get("item"))
        return out
    if isinstance(r, dict) and "id" in r:
        r = dict(r)
        r["item"] = r.pop("id")
        if "components" in r:
            r["nbt"] = _nbt_of(r.pop("components"))
        out["result"] = r
    return out


def _result_back(out):
    r = out.get("result")
    if out.get("type") == "minecraft:stonecutting" and isinstance(r, str):
        out["result"] = {"id": r, "count": out.pop("count", 1)}
    elif out.get("type") in ("minecraft:smelting", "minecraft:blasting", "minecraft:smoking",
                             "minecraft:campfire_cooking") and isinstance(r, str):
        out["result"] = {"id": r}
    elif isinstance(r, dict) and "item" in r:
        r = dict(r)
        r["id"] = r.pop("item")
        if "nbt" in r:
            nbt = r.pop("nbt")
            comps = {}
            for key, where in COMPONENT_NBT.items():
                node = nbt
                for p in where.split("."):
                    node = node.get(p) if isinstance(node, dict) else None
                if node is not None:
                    comps[key] = node
            r["components"] = comps
        out["result"] = r
    return out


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
    """A recipe as 1.20.1 reads it."""
    return _result(_recipe(obj, _ingredient))


def recipe_back(obj):
    """A recipe read back from this branch's files, as the generators write one."""
    return _result_back(_recipe(obj, _plain))


def _model(obj):
    if not isinstance(obj, dict) or not isinstance(obj.get("elements"), list):
        return obj
    out = dict(obj)
    elements = []
    for e in out["elements"]:
        if isinstance(e, dict) and "light_emission" in e:
            e = dict(e)
            glow = e.pop("light_emission")
            e["forge_data"] = {"block_light": glow, "sky_light": glow}
        elements.append(e)
    out["elements"] = elements
    return out


def _item_predicate(p):
    if not isinstance(p, dict):
        return p
    p = dict(p)
    items = p.get("items")
    if isinstance(items, str):
        if items.startswith("#"):
            del p["items"]
            p["tag"] = items[1:]
        else:
            p["items"] = [items]
    return p


def _advancement(obj):
    out = dict(obj)
    criteria = {}
    for name, c in out.get("criteria", {}).items():
        c = dict(c)
        if c.get("trigger") == "minecraft:inventory_changed" and isinstance(c.get("conditions"), dict):
            cond = dict(c["conditions"])
            if isinstance(cond.get("items"), list):
                cond["items"] = [_item_predicate(p) for p in cond["items"]]
            c["conditions"] = cond
        criteria[name] = c
    out["criteria"] = criteria
    return out


def _loot(obj):
    def fix(node):
        if isinstance(node, list):
            return [fix(x) for x in node]
        if not isinstance(node, dict):
            return node
        node = {k: fix(v) for k, v in node.items()}
        if node.get("function") == "minecraft:copy_components":
            ops = []
            for comp in node.get("include", []):
                where = COMPONENT_NBT.get(comp)
                if where is None:
                    raise ValueError(f"no 1.20.1 form for copying the component {comp}: add it to mc1201.COMPONENT_NBT")
                # the block entity saves the thing under its own last name ("shown"); the item keeps it at where
                ops.append({"source": where.split(".")[-1], "target": where, "op": "replace"})
            node = {"function": "minecraft:copy_nbt", "source": "block_entity", "ops": ops}
        elif node.get("function") == "minecraft:set_components":
            import json as _json
            node = {"function": "minecraft:set_nbt", "tag": _json.dumps(_nbt_of(node.get("components", {})))}
        return node
    return fix(obj)


# A multipart blockstate is baked once PER BLOCK STATE on 1.20.1 (as on 1.21.1), every part each time (1.21.4+ bakes it once). The
# neon signs (6,144 states x 400 parts, eight of them) ran the owner's client out of memory at 6.7 GB on 2026-12-05.
# Past this many state-part bakes a multipart becomes variants: each state names one model, a Forge composite of
# the parts that state draws (each child keeps its own render type and glow), the facing turn on the variant.
MULTIPART_LIMIT = 50_000


def _matches(when, state):
    if "OR" in when:
        return any(_matches(w, state) for w in when["OR"])
    if "AND" in when:
        return all(_matches(w, state) for w in when["AND"])
    return all(state.get(key) in str(want).split("|") for key, want in when.items())


def _keys(when, into):
    if "OR" in when or "AND" in when:
        for w in when.get("OR", []) + when.get("AND", []):
            _keys(w, into)
        return
    for key, want in when.items():
        into.setdefault(key, set()).update(str(want).split("|"))


def _flatten_multipart(path, obj):
    """The multipart at path as variants over composite models, or obj unchanged when it is cheap or cannot be."""
    import itertools
    import json
    import shutil
    parts = obj["multipart"]
    domains = {}
    for part in parts:
        _keys(part.get("when", {}), domains)
    for values in domains.values():
        if values <= {"true", "false"}:
            values.update(("true", "false"))
    keys = sorted(domains)
    combos = 1
    for key in keys:
        combos *= len(domains[key])
    if combos * len(parts) < MULTIPART_LIMIT:
        return obj
    if any(isinstance(p["apply"], list) and len(p["apply"]) != 1 for p in parts):
        return obj  # a random pick per part (texture versions) has no single-model form: left as it is
    folder, name = os.path.split(path)
    block = name[:-len(".json")]
    namespace = re.search(r"/assets/([^/]+)/blockstates/", path.replace(os.sep, "/")).group(1)
    out_dir = os.path.join(os.path.dirname(folder), "models", "block", "_mp", block)
    made, variants = {}, {}
    for values in itertools.product(*(sorted(domains[k]) for k in keys)):
        state = dict(zip(keys, values))
        drawn = [p["apply"][0] if isinstance(p["apply"], list) else p["apply"]
                 for p in parts if _matches(p.get("when", {}), state)]
        turns = {(a.get("x", 0), a.get("y", 0), a.get("uvlock", False)) for a in drawn}
        if not drawn or len(turns) != 1:
            return obj  # nothing drawn, or parts turned differently: no single-model form
        x, y, uvlock = turns.pop()
        models = tuple(a["model"] for a in drawn)
        if len(models) == 1:
            model = models[0]
        else:
            if models not in made:
                made[models] = f"{namespace}:block/_mp/{block}/{len(made)}"
            model = made[models]
        variant = {"model": model}
        if x:
            variant["x"] = x
        if y:
            variant["y"] = y
        if uvlock:
            variant["uvlock"] = True
        variants[",".join(f"{k}={v}" for k, v in state.items())] = variant
    shutil.rmtree(out_dir, ignore_errors=True)
    os.makedirs(out_dir, exist_ok=True)
    for models, model in made.items():
        composite = {
            "parent": models[0],  # its textures, so the particle is the first part's
            "loader": "forge:composite",  # 1.20.1: Forge's own loader id
            "children": {f"p{i}": {"parent": m} for i, m in enumerate(models)},
        }
        with open(os.path.join(out_dir, model.rsplit("/", 1)[1] + ".json"), "w") as f:
            json.dump(composite, f, separators=(",", ":"))
    return {"variants": variants}


def convert(path, obj):
    """Where a file goes and what goes in it on 1.20.1: (path, object), or None for a file this line does not have."""
    path = data_path(path)
    where = path.replace(os.sep, "/")
    if isinstance(obj, str):
        return path, obj
    if "/blockstates/" in where and isinstance(obj, dict) and "multipart" in obj:
        return path, _flatten_multipart(path, obj)
    m = re.search(r"/assets/([^/]+)/items/([^/]+)\.json$", where)
    if m:
        namespace, item = m.groups()
        model = obj.get("model", {})
        if model.get("type") != "minecraft:model":
            raise ValueError(f"{path}: an item definition of type {model.get('type')} has no 1.20.1 form; write its "
                             f"models/item file in the script (see creatures.py's hover cars)")
        if model["model"] == f"{namespace}:item/{item}":
            return None
        return os.path.join(os.path.dirname(os.path.dirname(path)), "models", "item", item + ".json"), {"parent": model["model"]}
    if "/models/" in where and where.endswith(".json"):
        return path, _model(obj)
    if re.search(r"/data/[^/]+/recipes/.+\.json$", where):
        return path, recipe(obj)
    if re.search(r"/data/[^/]+/advancements/.+\.json$", where):
        return path, _advancement(obj)
    if re.search(r"/data/[^/]+/loot_tables/.+\.json$", where):
        return path, _loot(obj)
    if re.search(r"/data/[^/]+/painting_variant/[^/]+\.json$", where):
        return None
    return path, obj


advancement = _advancement  # (catalogue.py writes the recipe book's unlocks itself)
