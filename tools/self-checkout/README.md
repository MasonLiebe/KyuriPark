# The self-checkout's pictures (2026-12-27)

The screens in the pictures are the page's own kiosk, so change the kiosk and make them again:

1. `node screen.mjs DIR` with the dev server on: the kiosk at each step, and the lights over it.
2. One at a time (`../archive-restage/common.py` waits its turn), `python` being one with Blender's `bpy` 5.3:
   - cover: `node ../archive-restage/kiosk-screen.mjs DIR day`, then `python cover-day.py dir=DIR cx=5.4 cy=12 cz=-1.9 tz=.22 tx=.05 f=2.8
     glare=260 gl=-7,-13,5.5 gs=9 key=0 wall=#e2e6e8 gap=3 sky=.9 air=#e4ebef sun=1.7 soft=.9 dir_=-1,1,-.45 win=4.6,2.8,3,.1 winat=-1.5,0,.6
     n=80 lens=43.6 shift=-.151 w=3168 h=1440 out=DIR/a.png` (`cover-day.jpg`), and `lens=68 shift=0 w=1080 h=2041` (`cover-day-tall.jpg`),
     both finished with .02 .012. The dark one before it, from `cover.py`, is in `redesign/self-checkout-work/cover-dark/`
   - the kiosk to press: `python front.py w=3520 h=1600 n=80 out=DIR/f.png` (`front.jpg`) and `tall=1 w=1280 h=1800` (`front-tall.jpg`),
     finished with .02 .008; it prints where the screen and the light are, for self-checkout.css
   - what staff see: `python cover.py scene=row dir=DIR w=2880 h=1296 n=80 stand=.62 gap=.16 rest=.025 floor=.16 lens=38 from=3.7,-5,0
     step=-1.95,2.7,0 turn=16 at=-1.2,-19,2.9 to=-.9,4,1.45 f=.9 focus=0,0,2 out=DIR/b.png` (`line.jpg`); again with `dim=1`, cut to the
     light of number 1 (`line-dim.jpg`, its place in self-checkout.css)
   - the yogurt at the counter: `python counter.py shot=DIR/stuck.png w=1600 h=2400 n=110 red=.6 emit=.2 sky=.85 air=#e6e1da wall=#d6d2cc
     at=4.3,-8.4,5.9 to=.62,-.95,1.25 lens=45 f=1.8 focus=0,-.4,2 win=2.3,1.9,3,.09 winat=.1,-.6,1.5 crinkle=.5 out=DIR/c.png`
     (`yogurt.jpg`, finished with .05 .010); `stuck.png` is the page's own kiosk at rest, 970 by 694, twice as large
3. `python ../archive-restage/finish.py DIR/a.png assets/images/checkout/cover-day.jpg .02 .012`, and so on.

`python3 drawings.py ../../redesign/self-checkout-work/drawings ../../assets/images/checkout` puts the team's
drawings, as cut from the reports, on one paper in the page's colors.

The 2025 prototype, drawn again because the originals (a class presentation's) were too low to show: same words, same
states. Its screens, top bars, notes and empathy map are live in `SelfCheckout.astro`. Its 3D model: from `site/`,
`node model-faces.mjs DIR` (copied where `playwright-core` is found) makes the screens and lights, then `model.py faces=DIR n=96`
with `scene=test size=15.6 turn=12 dir=0,-17,9 w=2400 h=1600` (`eight-lights.jpg`; `numbers=1` for `eight-numbers.jpg`), or
`scene=states size=8.9 turn=8 dir=-1.6,-17,8.6 w=1500 h=1960` (`three-states.jpg`), each through `model-ground.py`.
The two moments are those of the staff's test recording. The originals, and `originals.py` and `staged.py` that cut them,
are for `redesign/self-checkout-work/` only. `drawings.py` cleans the sketches and the storyboard, still the real ones.
