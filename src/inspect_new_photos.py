import os
from PIL import Image
import matplotlib.pyplot as plt

down_dir = r'C:\Users\v-mariorivas\Downloads'
out_dir = r'C:\Users\v-mariorivas\.gemini\antigravity-cli\brain\cd7e29aa-170b-4700-bc63-134df31b3c9f'

# 1. Inspect PXL_20261021_* photos
pxl_photos = sorted([os.path.join(down_dir, f) for f in os.listdir(down_dir) if f.startswith('PXL_20261021_') and f.endswith('.jpg')])
print(f"Found {len(pxl_photos)} PXL_20261021 photos")

# 2. Inspect 20261016_* photos (downloaded today at 19:52-19:55)
batch2_photos = sorted([os.path.join(down_dir, f) for f in os.listdir(down_dir) if f.startswith('20261016_') and f.endswith('.jpg')])
print(f"Found {len(batch2_photos)} 20261016 photos")

# Create contact sheet 1 for PXL photos
if pxl_photos:
    n = len(pxl_photos)
    cols = 4
    rows = (n + cols - 1) // cols
    fig, axes = plt.subplots(rows, cols, figsize=(20, 5 * rows))
    axes = axes.flatten()
    for i, p in enumerate(pxl_photos):
        img = Image.open(p)
        img.thumbnail((600, 600))
        axes[i].imshow(img)
        axes[i].set_title(os.path.basename(p), fontsize=9)
        axes[i].axis('off')
    for j in range(i + 1, len(axes)):
        axes[j].axis('off')
    plt.tight_layout()
    plt.savefig(os.path.join(out_dir, 'contact_sheet_pxl.jpg'), dpi=100)
    plt.close()
    print("Saved contact_sheet_pxl.jpg")

# Create contact sheet 2 for batch 2 photos (sample 16 of them)
if batch2_photos:
    sample_b2 = batch2_photos[::2][:16]
    fig, axes = plt.subplots(4, 4, figsize=(20, 18))
    axes = axes.flatten()
    for i, p in enumerate(sample_b2):
        img = Image.open(p)
        img.thumbnail((600, 600))
        axes[i].imshow(img)
        axes[i].set_title(os.path.basename(p), fontsize=9)
        axes[i].axis('off')
    plt.tight_layout()
    plt.savefig(os.path.join(out_dir, 'contact_sheet_batch2.jpg'), dpi=100)
    plt.close()
    print("Saved contact_sheet_batch2.jpg")
