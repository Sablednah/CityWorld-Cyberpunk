# Brief: paintings for the walls of a cyberpunk city (Minecraft mod, pixel art)

These hang inside the flats, offices, bars and corridors of a cyberpunk city in a Minecraft mod, in the frames the
game gives a painting. They are what the people of that city would put on a wall: corporate art in a lobby, a band
poster in a bedroom, a faded print in a noodle bar. Each is seen from two or three blocks away, indoors.

## Sizes

A painting covers whole blocks, and the mod draws **32 pixels to a block**:

| Blocks (wide x high) | Draw it at | How many |
|---|---|---|
| 1 x 1 | 32 x 32 | 10 |
| 2 x 1 | 64 x 32 | 6 |
| 1 x 2 | 32 x 64 | 6 |
| 2 x 2 | 64 x 64 | 8 |
| 4 x 2 | 128 x 64 | 4 |
| 2 x 3 | 64 x 96 | 3 |
| 3 x 3 | 96 x 96 | 3 |

Deliver each as a PNG scaled up exactly 8 times (a 32 x 32 painting is a 256 x 256 file), every pixel a hard
8 x 8 square: no blur, no anti-aliasing. Leave the outermost pixel all round a single dark colour (#101016): it is
the frame's shadow line.

## The look

Pixel art with a limited palette, 12 to 24 colours a picture. Dark grounds, neon accents (pink, cyan, amber,
violet, acid green), but not every one a neon sign: some should be quiet, so a room has something to rest on.

## Subjects (use these, or more in the same vein)

- The city: a skyline at sunset behind a lattice of cables; rain on a window with the street's signs smeared
  behind it; a canal between towers; a rooftop garden under glass; an airship over the stacks; a hover car in a
  lit tunnel; the market at night from above.
- People, without faces you could name: a figure in a visor; a courier on a bike seen from behind; two hands and
  a cup of tea; a portrait made of scanlines.
- Prints a corporation hangs in a lobby: a single geometric shape; a circuit board as a map; a horizon of grid
  lines; a blueprint of a spinner or a tower; a calm gradient with one line across it.
- Posters: a band called STATIC BLOOM; a film called THE LONG RAIN; a boxing night; a missing cat; a transit map;
  a propaganda poster for the City Weather Office ("it is always clearing up").
- Still lifes and nature that the city has lost: a bonsai, a koi, a bowl of oranges, a mountain, a moth.
- A rat, well painted, in a gilt frame. (The mod has pet rats.)

## Rules

- **Nothing copied from or imitating a real artwork, film, game, brand, band or person.** Invented names only.
- No readable small print: text under 5 pixels high becomes rows of blocks.
- Nothing sexual or gory.

## Names

`painting_<what>_<wide>x<high>.png`, lower case: `painting_skyline_sunset_4x2.png`. Also give each a short title a
player would see ("Sunset Over the Stacks") in a text file, one line a painting: `file name | title`. One zip.
