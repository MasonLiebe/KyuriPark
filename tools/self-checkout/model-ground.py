"""python3 model-ground.py IN.png OUT.png: the model and its soft shadow on the page's pale ground."""
import sys
from PIL import Image
i = Image.open(sys.argv[1]).convert('RGBA'); g = Image.new('RGBA', i.size, (241, 240, 237, 255)); g.alpha_composite(i)
g.convert('RGB').save(sys.argv[2], quality=93, subsampling=0, optimize=True)
