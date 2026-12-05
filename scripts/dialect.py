"""26.3: what the game reads differently on this line, applied to every file the generators write (their write
functions call port). The tables in the generators stay in the form the older lines read, so one table serves
every branch; only this file knows 26.3's forms. Each was read from the game's own files and codecs:

- loot tables: a pool's, an entry's and a function's "conditions" list is one "condition" (several: all_of with
  "terms"); "functions" is "modifier"; a condition or a function names itself by "type", where it was "condition"
  or "function"; block_state_property {block, properties} is match_block {blocks, state}.
- a villager trade's "given_item_modifiers" list is one "given_item_modifier", in the same form.
- a model element's "shade": false is no longer read (the element would be shaded); the game's own models now say
  "shade_direction_override": "up" (lit as a face that looks up is: fully) where they said it.
"""


def _loot(o):
    if isinstance(o, list):
        return [_loot(v) for v in o]
    if not isinstance(o, dict):
        return o
    out = {}
    for k, v in o.items():
        if k == "conditions":
            terms = [_loot(c) for c in v]
            if terms:
                out["condition"] = terms[0] if len(terms) == 1 else {"type": "minecraft:all_of", "terms": terms}
        elif k == "functions":
            mods = [_loot(f) for f in v]
            if mods:
                out["modifier"] = mods[0] if len(mods) == 1 else mods
        elif k in ("condition", "function") and isinstance(v, str):
            out["type"] = v
        else:
            out[k] = _loot(v)
    if out.get("type") == "minecraft:block_state_property":
        out = {"type": "minecraft:match_block", "blocks": out["block"], "state": out.get("properties", {})}
    return out


def _model(o):
    for e in o.get("elements", []):
        if e.get("shade") is False:
            del e["shade"]
            e["shade_direction_override"] = "up"
        elif "shade" in e:
            del e["shade"]
    return o


def port(path, obj):
    """The object as this line's game reads it; path says what kind of file it is."""
    if not isinstance(obj, dict):
        return obj
    p = path.replace("\\", "/")
    if "/loot_table/" in p:
        return _loot(obj)
    if "/villager_trade/" in p and "/tags/" not in p and "given_item_modifiers" in obj:
        obj = dict(obj)
        mods = _loot(obj.pop("given_item_modifiers"))
        if mods:
            obj["given_item_modifier"] = mods[0] if len(mods) == 1 else mods
        return obj
    if "/models/" in p:
        return _model(obj)
    return obj
