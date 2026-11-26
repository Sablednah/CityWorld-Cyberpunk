# Dev tools (not part of the mod)

Nothing here is built into the mod's jar.

## shotmod: screenshots from a test client, no hands

A tiny client-only mod (`cwshots`) that, once a world is joined, runs `run/shots.txt` line by line:

    cmd <server command>      e.g. cmd tp @a 18 71 -121 0 0   (x y z yaw pitch; yaw 0 south, 90 west, 180 north)
    wait <ticks>              let the chunks draw (200 or more after a teleport; 400 for the first)
    shot <name>               -> run/screenshots/<name>.png
    quit                      prints "CWSHOTS: complete" (the client is left running: stop it yourself)

It also answers the "experimental settings, back up?" prompt on the way in. To use it:

    ./gradlew -p devtools/shotmod build
    cp devtools/shotmod/build/libs/cwshots-*.jar run/mods/
    # a world to look at: a probe world from CityWorld's hooks branch, copied to run/saves/probe
    ./gradlew runClient -PquickPlay=probe          # wait for "CWSHOTS: complete" in the output, then kill by PID

`run/options.txt` wants `pauseOnLostFocus:false` (an unfocused window pauses and no tick runs), sound off and
`onboardAccessibility:false`. Take the jar out of `run/mods` when done.

## probe: reading a generated world back

Run from CityWorld's hooks checkout (they import its `scripts/region_dump.py`): `sec.py` prints plans and sections
with this mod's blocks as letters; `heights.py`, `plan.py` and `beamfit.py` measured wires, fire escapes and beams.
