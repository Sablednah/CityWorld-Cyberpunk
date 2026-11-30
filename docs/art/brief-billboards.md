# Brief: billboard adverts for a cyberpunk city (Minecraft mod)

You are making advertising art for the screens of a cyberpunk city in a Minecraft mod. The city is rain-dark, crowded
and lit by neon: megacorporations, street food, cheap implants, transit, weather warnings. Every screen in the city
picks one of these pictures, so they are seen from a street away, at night, small. Bold shapes and few words win.

## What to make

Thirty adverts, each a single still picture, as **pixel art**. Ten in each of three shapes:

| Shape | Draw it at | Deliver it as |
|---|---|---|
| Wide, 2:1 | 128 x 64 pixels | PNG, 1024 x 512, each pixel an exact 8 x 8 square |
| Square, 1:1 | 96 x 96 pixels | PNG, 768 x 768, each pixel an exact 8 x 8 square |
| Tall, 2:3 | 64 x 96 pixels | PNG, 512 x 768, each pixel an exact 8 x 8 square |

The picture is shrunk back to the small size by the mod's tools, so it must really be drawn on that small grid: hard
square pixels, no blur, no gradients smoother than a few steps, no anti-aliased text.

## The look

- A near-black ground (about #06080E), then two or three saturated colours a picture: hot pink, cyan, amber, acid
  green, electric blue, violet, signal red, white. A soft glow of a pixel or two round the bright shapes.
- One big simple subject (a bowl of noodles, an eye, a pill, a skyline, a face in a visor, a train) and at most
  three or four words in thick block capitals at least 7 pixels high. Letters thinner than 2 pixels vanish.
- The whole advert inside the frame with a margin of 3 pixels: the screens show the full picture and nothing is
  cropped, so nothing important may touch the edge.
- Faint horizontal scanlines are welcome. Photographic detail is not: it turns to mud at this size.

## The brands (all invented: use these or invent more in the same voice)

Zenith Biotek (implants, "live up"), Orbital (space elevators and off-world lots), Kessler Noodle (street food),
Nyx Cola, Hai Sushi, Lumen Transit, Ward Security, Tidewater Estates, Mirai Robotics, Static FM, Halcyon Sleep
Clinics, Pale Horse Couriers, Greenroom Hydroponics, Blue Hour Bar, Second Skin (clothing), the City Weather Office.
Plus a few with no brand at all: SALE, OPEN 24H, NO SIGNAL, a missing-cat notice, a wanted notice, an election poster.

## Rules

- **No real companies, logos, products, people or characters**, and nothing that imitates one. No real-world flags
  or political symbols.
- No readable small print. If a line of text would be under 5 pixels high, draw it as a row of blocks instead.
- Any script that is not English should be invented shapes that only look like writing.
- Nothing sexual or gory: the mod is played by all ages.

## Optional: movement

If you can keep a picture pixel-identical between versions, add a second frame for some adverts with one thing
changed (the sign's tube unlit, the eye closed, the steam shifted, the text swapped for its second line). Name it
with `_2` on the end. The mod will flip between them. Do not try for smooth animation.

## Names

`ad_<brand>_<shape>.png`, lower case, for example `ad_kessler_noodle_wide.png`, `ad_nyx_cola_tall.png`,
`ad_nyx_cola_tall_2.png`. Send them as one zip.
