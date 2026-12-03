# CityWorld hover cars

Three original, compact cyberpunk hover cars, with editable Blockbench Modded Entity projects and Java exports.

| Folder | Design | Body cubes | Glass cubes | Maximum triangles | Highest point |
|---|---|---:|---:|---:|---:|
| everyday | Commuter: practical wedge, inset roof, chunky bumpers | 36 | 8 | 528 | Y32 |
| executive | Executive: longer bonnet, pearl paint, dark panoramic roof, saddle seats | 38 | 8 | 552 | Y32 |
| split_arm | Outrider: narrow centre nose, separate front wheel housings on angled arms | 42 | 8 | 600 | Y33 |

Counts include the interior. Triangles are an upper bound of twelve per cuboid, including hidden faces. These are static models without animation or a built-in hover offset. Vents, wheel centres, panel lines, handles and lights use texture detail. Frame rate has not been measured in a populated Minecraft car park.

## Open these first

Open `hover_<style>_preview.bbmodel` to see the assembled car. Its `body` and `glass` groups are separate. This preview uses one 256×256 atlas because Modded Entity has a single texture size.

For game integration use these two projects, or their corresponding Java exports:

- `hover_<style>.bbmodel`: opaque body, 256×256 UV atlas.
- `hover_<style>_glass.bbmodel`: translucent glass, 128×64 UV atlas.

The preview project offsets glass UVs by (+128,+192) into a reserved region of the body atlas. The separate glass project has the correct unshifted 128×64 UVs for your glass pass. **Do not use the preview project's glass UVs with the standalone glass PNG.** The reserved patch is unused by all body geometry.

Each project embeds its default texture, so it opens without broken texture paths. The separate PNGs are also included. All five paints share a model's UV layout: red, white, black, blue and yellow. The default previews use yellow for Commuter, white for Executive and blue for Outrider. Paint layouts differ between the three models.

## Preserved dimensions and seating

All dimensions below are in model pixels, Y measured upwards from the ground, matching the supplied placeholder.

| Property | Value |
|---|---|
| Body footprint, including rotated corners | X −18…+18; Z −34…+34: 36×68 px |
| Nose / forward direction | −Z |
| Driver hip position | X +8, Y8, Z +8 |
| Passenger hip position | X −8, Y8, Z +8 |
| Cushion bounds, driver | X2…14; Y6…8; Z2…14 |
| Cushion bounds, passenger | X−14…−2; Y6…8; Z2…14 |
| Main roof underside | Y29 for all cars |
| Unridden maximum Y | 32, 32, 33 respectively |
| Maximum Y after the game's +4.5 px lift, before bobbing | 36.5, 36.5, 37.5 respectively |
| Lift-pad bottom | Y1, matching the placeholder's rest position |

Both original seat positions are unchanged. The roof is raised one pixel from the placeholder. The seated player head volume (8×8×8, centred over each seat, top at Y28.4) was checked against the opaque parts, including the sloping pillars. No model-space hover lift is baked in; keep your existing lift/bob logic.

The Outrider's front pan narrows to leave actual open gaps between its nose and the two wheel pods. The angled arms connect those pods to the cabin. These are static hover housings; no additional wheel animation or parking width is required.

## Java and rendering

The six `.java` files are actual Blockbench exports using its **Minecraft 1.17 or later / Mojang mappings** template, matching the placeholder's export setting. They are useful starting points for your existing code-built models. Add your package and imports, replace the sample `modid` in `LAYER_LOCATION`, and register/bake each layer. For a newer Minecraft renderer API or other mappings, export again from the `.bbmodel` using the target version, or copy its layer definitions into your existing implementation. No mod repository or Minecraft build was supplied, so these classes have not been compiled against your mod.

Blockbench's normal Java export converts its editing coordinates: X is mirrored and Y is inverted, with the body/glass root at Java Y24. For example the driver cushion top is Java local Y−8 and X−14…−2. That is the standard entity-model conversion; use the same model pose for body, passengers and glass. The seat table above remains in the original placeholder's model coordinates.

Render in your existing order:

1. Opaque body with its selected 256×256 paint texture.
2. Riders at the preserved seat positions.
3. Glass model with its own 128×64 glass PNG and a translucent render type.

Apply identical vehicle transforms, lift and bobbing to both model layers. Glass opacity is deliberately low (34/255, with sparse 48/255 reflections) so riders remain visible. The PNG needs alpha blending rather than a cutout-only pass. Keep the glass translucent when editing its texture. Body lights are painted colour; emissive lighting is left to your renderer.

## Verification and previews

`preview_all.png` shows front and rear views rendered from the supplied geometry and UVs, rather than concept art. Each folder includes larger front, rear and top views. `geometry.json` is a compact editable source description of the same cuboids, pivots, UVs and materials.

`specification.json` records transformed bounds, counts, seats and clearances. `blockbench_validation.json` records successful imports of all nine projects in Blockbench 5.2.4, its independently measured bounds, texture sizes, and Java export results. All cube dimensions are whole pixels, all UVs lie within their intended atlases, and the models use cuboids and bone rotations supported by Modded Entity.

The provided geometry and texture designs were created for this CityWorld request. There are no real manufacturer badges or copied vehicle logos.
