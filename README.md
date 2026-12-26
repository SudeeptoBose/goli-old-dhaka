# Goli, a drift through Old Dhaka

![A lane in Old Dhaka drawn in points, with a rickshaw, shop signs and tangled cables](share.jpg)

Scroll down Shakhari Bazar, through a power cut and a corridor house, then over the roofs to Ahsan Manzil. On the closing map, click a place to fly back to it. Everything on screen is a point cloud drawn with plain WebGL 2, no libraries. About 4 million points on a computer, about half that on a phone.

Nobody scanned this. It is a 3D model built in code from open map data, then measured with a virtual laser.

## What is real and what is made up

- From open maps: streets, river, building outlines and many of the floor counts for about 14,700 buildings.
- From satellites: building heights.
- Made up: shopfronts, shop names, people, rickshaws, wires, balconies, the corridor house, and small houses where the map had gaps along the lane. Ahsan Manzil and the Armenian Church stand on their mapped spots; their details are modelled by hand and approximate.

## Put it online

It is a static site with no build step. Import the repository in Vercel and deploy it as it is. The preview picture address in `index.html` assumes https://goli-old-dhaka.vercel.app, so change the `og:` and `twitter:` lines if the address is different.

To try it locally: `python3 -m http.server` in this folder, then open http://localhost:8000.

## Build the points again

`source/` holds the scripts, written for Python 3 and Node on Linux. They use fixed paths: put them in `/root/goli/src`, the site files in `/root/goli/site`, and make an empty `/root/goli/build`.

1. `overture.py`, `heights.py` and `city.py` fetch and join the map data.
2. `signs.cjs` draws the shop signs from `signs.html`. It and `finish.py` need the Galada, Atma and Hind Siliguri fonts in `build/`.
3. `all.sh` models, scans and packs everything, in a few minutes. The page only loads `street-0` to `street-5` and `city-0` to `city-3`; delete the higher numbers.

The camera path is `path.json`. After changing only that, run `finish.py`, then `clear.py`, which checks the camera never goes underground or through a wall.

## Credits

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) (ODbL) and [Overture Maps Foundation](https://overturemaps.org). Outlines and heights from [Google Open Buildings](https://sites.research.google/gr/open-buildings/) (CC BY 4.0) and Microsoft. Keep these on the page. Fonts: Galada and Hind Siliguri (SIL Open Font License, see `fonts/OFL.txt`).

An experiment by [Really Tired Studios](https://studio.sudeeptobose.com).
