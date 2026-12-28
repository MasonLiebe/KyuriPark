# Archive's pictures of 2026-12-24

- `030-stone.jpg`, the self-checkout: `node screen.mjs DIR` draws its screen (`screen.html`), `python checkout.py shot=DIR/ui.png red=.6 emit=.17 sky=.85 air=#e6e1da wall=#d6d2cc suncol=1,.965,.91 at=4.3,-8.4,5.9 to=.46,-.72,1.5 lens=57 f=1.4 focus=0,-.4,2 win=2.3,1.9,3,.09 winat=.1,-.6,1.5 crinkle=.5 n=128 w=2048 h=1536 out=DIR/a.png` renders the counter, `python finish.py DIR/a.png OUT.jpg .05 .010` adds the film.
- `030-day.jpg`, the one in Archive since 2026-12-27: the same kiosk and light by day, on a post under a pale gray sky. `node kiosk-screen.mjs DIR day` (dev server on), `python checkout-day.py dir=DIR wall=#e6e8ea gap=14 sky=1 air=#e9edf1 cx=5.4 cy=12 cz=-1.9 tz=.22 tx=.05 lens=74 f=2.8 glare=260 gl=-7,-13,5.5 gs=9 key=0 n=128 w=2048 h=1536 out=DIR/a.png`, then `finish.py DIR/a.png OUT.jpg .02 .012`.
- `030-line.jpg`, the one before it: the research page's own kiosk with its light, in the dark. `node kiosk-screen.mjs DIR` (dev server on), `python checkout.py shot=DIR/ui.png light=DIR/light.png cups= sun=0 emit=.95 glow=4 air=#8fa0c0 sky=.02 red=.025 wall=#55504a areas="-9,-3,4,0,0,2,3,260,.75,.85,1;5,2,4.5,0,0,1.8,1.5,120,.8,.88,1;3,-6,3.5,-.1,-1.6,.4,1.2,34,1,.93,.85" at=4.3,-8.4,5.9 to=.1,-.68,1.86 lens=44.5 f=1.4 focus=0,-.4,2 yx=-.1 crinkle=.5 n=128 w=2048 h=1536 out=DIR/a.png`, then `finish.py DIR/a.png OUT.jpg .12 .010`.
- `034-sun.jpg`, the dragon's charms: `python3 charms.py DIR` (needs scipy) cuts them as `archive-grade/keyring.py` does, `python keyring3d.py dir=DIR wall=#d2d0ce ev=0 n=96 w=1800 h=2250 out=DIR/b.png`, then `finish.py DIR/b.png OUT.jpg .03 .010`.
- `034-flat.jpg`, the whole key ring on pale paper from straight above, the one in Archive since 2026-12-27: see `redesign/keyring-flat/README.md`.
- `029-clean.jpg`, the meerkat without its color fringes: `node meerkat.mjs`.

`python` is one with Blender's `bpy` 5.3 and Pillow. Renders run one at a time (`common.py`).
