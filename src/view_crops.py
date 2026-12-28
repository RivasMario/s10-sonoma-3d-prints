import os
from PIL import Image
import matplotlib.pyplot as plt

down_dir = r'C:\Users\v-mariorivas\Downloads'
crops = ['side_profile_crop.jpg', 'top_view_crop.jpg', 'bottom_view_crop.jpg', 
         'crop_part_no.jpg', 'cavity_rails_crop.jpg', 'dash_opening_crop.jpg']

fig, axes = plt.subplots(2, 3, figsize=(18, 12), dpi=140)
axes = axes.flatten()

for i, f in enumerate(crops):
    p = os.path.join(down_dir, f)
    if os.path.exists(p):
        img = Image.open(p)
        axes[i].imshow(img)
        axes[i].set_title(f, fontsize=12, fontweight='bold')
    axes[i].axis('off')

plt.tight_layout()
out_p = r'C:\Users\v-mariorivas\.gemini\antigravity-cli\brain\cd7e29aa-170b-4700-bc63-134df31b3c9f\user_reference_crops.jpg'
plt.savefig(out_p, dpi=140)
print("Saved user_reference_crops.jpg")
