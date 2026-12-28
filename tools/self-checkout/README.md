# The self-checkout's pictures (2026-12-27)

The screens in the pictures are the page's own kiosk, so change the kiosk and make them again:

1. `node screen.mjs DIR` with the dev server on: the kiosk at each step, and the lights over it.
2. One at a time (`../archive-restage/common.py` waits its turn), `python` being one with Blender's `bpy` 5.3:
   - cover: `python cover.py shot=DIR/ui.png light=DIR/light.png w=2880 h=1800 n=110 turn=22 lens=62 to=-.85,0,2.2 wall=60 out=DIR/a.png`,
     the tall one (`tile.jpg`) `w=1440 h=2800 tall=1 n=110 turn=16 lens=47 to=0,0,2.2 wall=60`
   - what staff see: `python cover.py scene=row dir=DIR w=2880 h=1250 n=100 out=DIR/b.png` (`floor.jpg`); again with
     `dim=1`, cut to the light of number 1 (`floor-dim.jpg`, its place in self-checkout.css)
3. `python ../archive-restage/finish.py DIR/a.png assets/images/checkout/cover.jpg .10 .008`, and so on.

`python3 drawings.py ../../redesign/self-checkout-work/drawings ../../assets/images/checkout` puts the team's
drawings, as cut from the reports, on one paper in the page's colors.
