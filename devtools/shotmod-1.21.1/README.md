# shotmod-1.21.1: screenshots from a 1.21.1 test client, no hands

A dev-only, client-only NeoForge mod (`cwshots`, Minecraft 1.21.1, NeoForge 21.1.251, Java 21) that, once a
world is joined, runs `run/shots.txt` line by line and saves screenshots. It is the 1.21.1 port of
`devtools/shotmod` on the mod's `main` branch (1.21.11), and its own Gradle project with its own dev client:
it is used to look at Yuushya Townscape and CityWorld blocks on 1.21.1 (Yuushya has no 1.21.11 build).
Never shipped; nothing here goes into the mod's jar.

## Build, set up, run

    export JAVA_HOME=/mnt/d/Repos/sable/CityWorld-ReForged/tools/jdk21 PATH=$JAVA_HOME/bin:$PATH
    cd devtools/shotmod-1.21.1
    ../../gradlew build                     # compile check (the dev run loads the classes, no jar needed)
    ./setup.sh                              # mods, options.txt, a world (see below)
    ./showroom.py run/shots.txt 200 600 yt yuushya:water_dispenser yuushya:package_0 'yuushya:vending_machine_blue_v!tall'
    DISPLAY=:0 ../../gradlew runClient -PquickPlay=probe > client.log 2>&1 &
    # wait for "CWSHOTS: complete" in client.log (several minutes in software GL), look at run/screenshots/,
    # then kill the client by PID (below)

`setup.sh [save folder]` copies into `run/` (all git-ignored):

- `run/mods/`: the NEWEST `cityworld-*+mc1.21.1.jar` by time from CityWorld's `mc1.21.1` worktree
  `build/libs` (the file name's version is not bumped between releases, so it goes by time; override the
  folder with `CITYWORLD_LIBS`), and `yuushya-2.3.0-neoforge-1.21.1.jar` + `architectury-13.0.12-neoforge.jar`
  from that worktree's `run/mods` (`CITYWORLD_RUNMODS`). It never builds CityWorld.
- `run/options.txt`: `onboardAccessibility:false` (or the client sits at the first-launch screen),
  `pauseOnLostFocus:false` (an unfocused window pauses and no tick runs), every `soundCategory_*:0.0`,
  render distance 8, `version:3955`. Existing other keys are kept.
- `run/saves/probe/`: a COPY of the owner's `Instances/1.21.1/saves/New World (17)` (or the save given),
  taken once; delete it for a fresh copy. The original is never written.

The client runs with `-Xmx3G` (`client_heap` in gradle.properties) at 1280 by 720. To stop it, find the java
whose working directory is this `run/` and kill that PID:

    for p in $(pgrep java); do [ "$(readlink /proc/$p/cwd)" = "$PWD/run" ] && kill $p; done

Never `pkill -f` a pattern that is also in your own command line: it kills your own shell.

## Script commands (`run/shots.txt`)

    cmd <server command>   run as the SERVER (permission 4, no entity): @p, never @s
    wait <ticks>           400 before the first shot, ~70 after a teleport (the server lags under load)
    shot <name>            -> run/screenshots/<name>.png
    use                    right click the block/entity looked at (not as a spectator)
    attack                 left click (start breaking) the block looked at
    hold <key> on|off      forward|back|left|right|jump|sneak held down until let go
    camera first|back|front
    where                  the player's position and vehicle, to the log
    screen keep|close      leave an opened screen (a container, the creative inventory) up for a shot
    creative <tab id> <row>  the creative inventory on that tab (e.g. minecraft:building_blocks), scrolled to a row
    quit                   prints "CWSHOTS: complete" (the client stays running: kill it)
    # ...                  a comment; an unknown line is logged and skipped

A script whose FIRST line is `customize <world type path> <shots> <scroll>` drives the title screen instead:
Create New World, picks the world type whose id path matches, opens its Customize screen and takes that many
`customize_<n>.png` shots, scrolling between them. Run the client WITHOUT `-PquickPlay` for it.
The "experimental settings, back up?" prompt on the way into a world is answered (no backup).

Every command of the 1.21.11 rig is here; what changed for 1.21.1: `Screenshot.grab` has no scale argument,
`CreateWorldScreen.openFresh` takes the screen to return to (not a Runnable), `ResourceKey.location()` (not
`identifier()`), `BuiltInRegistries.CREATIVE_MODE_TAB.get(ResourceLocation)` (not `getValue(Identifier)`).
`use`, `attack`, `hold`, `camera`, `creative` and `customize` compile against 1.21.1's API (checked in the
decompiled sources) but only `cmd`, `wait`, `shot` and `quit` were exercised when the rig was built.

## showroom.py

    showroom.py [--first-wait 400] [--wait 70] <shots.txt> <x> <z> <prefix> <block>...

One bay per block along +x, 10 apart, on a glass platform at y 280 (air cleared above it): the block alone, a
run of three side by side, and a stack three high, left to right; the camera stands south of the bay looking
north and takes `shot <prefix>_<n>`. A block may carry properties (`yuushya:package_0[facing=north]`).
`<block>!tall` is a three-cell piece (fridge, vending machine, cars): `pos=bottom/middle/top` one above another
counts as one item, because only the middle has a model and one cell alone is invisible; its stack is nine high
and the camera backs off. The player is made a spectator first (a spectator does not fall when teleported into
the air), time is set to noon with the daylight and weather cycles off, and the bays' chunks are forceloaded
while the script runs. Pick x, z near where the save's player stands so the first teleport is cheap
(`New World (17)`'s player is near 195, 599).

Yuushya's `facing` is the piece's BACK, so its default `facing=north` shows the front to the camera.

## Traps

- `run/options.txt` needs `onboardAccessibility:false`, or a fresh run dir waits at the accessibility screen.
- `cmd` lines are the server's: `@s` matches nothing.
- Under load (self-tests on the same machine) the integrated server runs behind the client: give a teleport
  ~70 ticks before a `shot`, and the first one ~400 while the world loads.
- `shot` grabs the last rendered frame from the client tick: a `wait` before it is what lets the chunks draw.
- Startup logs Yuushya recipe parse errors and "Missing textures in model yuushya:sign_14 / ashtray /
  knife_rest / decorated_refrigerator" warnings: Yuushya's own, harmless for the rig.
- First proof run (2026-12-05, two self-tests on the machine): launch to world 1.5 minutes, the four-bay
  showroom done 3 minutes after `runClient`. A neighbouring bay shows at the frame's edge; that is expected.
- The run dir's world is the one CityWorld generated with whatever jar the owner had; new chunks generate with
  the jar in `run/mods`.
