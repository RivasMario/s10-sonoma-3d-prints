import os
import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from stl import mesh

scratch_dir = r'C:\Users\v-mariorivas\.gemini\antigravity-cli\brain\cd7e29aa-170b-4700-bc63-134df31b3c9f\scratch'
stl_dir = r'C:\Users\v-mariorivas\s10-sonoma-3d-prints\stls\accessories'

stl_usb = os.path.join(stl_dir, 'S10_dual_usb_lighter_replacement.stl')
stl_cubby = os.path.join(stl_dir, 'S10_lighter_cubby_pocket.stl')

m_usb = mesh.Mesh.from_file(stl_usb)
m_cubby = mesh.Mesh.from_file(stl_cubby)

fig = plt.figure(figsize=(18, 12))

# 1. Dual USB 3D Isometric View
ax1 = fig.add_subplot(2, 2, 1, projection='3d')
poly1 = Poly3DCollection(m_usb.vectors, facecolors='#34495e', edgecolors='#1a252f', linewidths=0.2, alpha=0.9)
ax1.add_collection3d(poly1)
scale1 = np.concatenate([m_usb.points]).flatten()
ax1.auto_scale_xyz(m_usb.x.flatten(), m_usb.y.flatten(), m_usb.z.flatten())
ax1.set_title("Option A: Dual USB-C / 12V Fast Charger Bezel (Isometric)", fontsize=13, fontweight='bold')
ax1.set_xlabel("X (Width mm)")
ax1.set_ylabel("Y (Height mm)")
ax1.set_zlabel("Z (Depth mm)")
ax1.view_init(elev=30, azim=-55)

# 2. Dual USB Front View
ax2 = fig.add_subplot(2, 2, 2)
ax2.scatter(m_usb.x.flatten(), m_usb.y.flatten(), s=1, color='#2c3e50', alpha=0.5)
ax2.set_title("Dual USB Bezel: Front Elevation\n(78.0mm W x 42.0mm H + 12mm Mounting Tab)", fontsize=12, fontweight='bold')
ax2.set_xlabel("Width (mm)")
ax2.set_ylabel("Height (mm)")
ax2.axis('equal')
ax2.grid(True, linestyle='--', alpha=0.6)

# 3. Cubby Pocket 3D Isometric View
ax3 = fig.add_subplot(2, 2, 3, projection='3d')
poly3 = Poly3DCollection(m_cubby.vectors, facecolors='#27ae60', edgecolors='#1e8449', linewidths=0.2, alpha=0.9)
ax3.add_collection3d(poly3)
ax3.auto_scale_xyz(m_cubby.x.flatten(), m_cubby.y.flatten(), m_cubby.z.flatten())
ax3.set_title("Option B: Direct-Fit Mini Storage Cubby / Coin Pocket (Isometric)", fontsize=13, fontweight='bold')
ax3.set_xlabel("X (Width mm)")
ax3.set_ylabel("Y (Height mm)")
ax3.set_zlabel("Z (Depth mm)")
ax3.view_init(elev=30, azim=-55)

# 4. Cubby Pocket Top/Side View
ax4 = fig.add_subplot(2, 2, 4)
ax4.scatter(m_cubby.x.flatten(), m_cubby.z.flatten(), s=1, color='#27ae60', alpha=0.5)
ax4.set_title("Mini Cubby: Top View (78.0mm Width x 48.5mm Total Depth)", fontsize=12, fontweight='bold')
ax4.set_xlabel("Width (mm)")
ax4.set_ylabel("Depth (mm)")
ax4.axis('equal')
ax4.grid(True, linestyle='--', alpha=0.6)

plt.tight_layout()
out_render = os.path.join(scratch_dir, 'cad_models_preview.png')
plt.savefig(out_render, dpi=200)
print(f"Saved CAD render to: {out_render}")
