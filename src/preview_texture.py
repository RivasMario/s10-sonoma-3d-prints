import os
from PIL import Image

tex_path = r'C:\Users\v-mariorivas\s10-sonoma-3d-prints\scan_lighter\3DModel.jpg'
out_path = r'C:\Users\v-mariorivas\.gemini\antigravity-cli\brain\cd7e29aa-170b-4700-bc63-134df31b3c9f\scratch\texture_medium.jpg'

img = Image.open(tex_path)
print("Texture size:", img.size)

# Resize to 1600x1600 for inspection
img_small = img.resize((1600, 1600), Image.Resampling.LANCZOS)
img_small.save(out_path, quality=85)
print("Saved texture_medium.jpg")
