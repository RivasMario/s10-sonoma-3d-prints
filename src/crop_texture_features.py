import os
from PIL import Image

tex_path = r'C:\Users\v-mariorivas\s10-sonoma-3d-prints\scan_lighter\3DModel.jpg'
out_dir = r'C:\Users\v-mariorivas\.gemini\antigravity-cli\brain\cd7e29aa-170b-4700-bc63-134df31b3c9f\scratch'

img = Image.open(tex_path)
W, H = img.size

# Crop 1: The Stanley tool (around 1200-1500 / 1600 -> in 4096: ~3000-3800, ~900-1600)
# Let's crop in 4096 coordinates:
# x: 3000 to 3800, y: 900 to 1600
crop_stanley = img.crop((int(W * 1250/1600), int(H * 350/1600), int(W * 1500/1600), int(H * 650/1600)))
crop_stanley.save(os.path.join(out_dir, 'crop_stanley.jpg'), quality=95)

# Crop 2: The bracket / housing
crop_housing = img.crop((int(W * 450/1600), int(H * 350/1600), int(W * 850/1600), int(H * 950/1600)))
crop_housing.save(os.path.join(out_dir, 'crop_housing.jpg'), quality=95)

# Crop 3: Another view of housing in center
crop_center = img.crop((int(W * 600/1600), int(H * 700/1600), int(W * 1100/1600), int(H * 1250/1600)))
crop_center.save(os.path.join(out_dir, 'crop_center.jpg'), quality=95)

print("Saved texture crops!")
