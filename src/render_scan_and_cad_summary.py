import os
import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from stl import mesh

scratch_dir = r'C:\Users\v-mariorivas\.gemini\antigravity-cli\brain\cd7e29aa-170b-4700-bc63-134df31b3c9f\scratch'
stl_dir = r'C:\Users\v-mariorivas\s10-sonoma-3d-prints\stls\accessories'

verts = np.load(os.path.join(scratch_dir, 'verts_leveled.npy'))
colors = np.load(os.path.join(scratch_dir, 'scan_colors.npy'))

# Scale factor
scale_factor = 771.0 # mm/unit calibrated from Stanley knife handle span (107.95mm)

# Filter objects above desk: include the full Stanley knife
obj_mask = (verts[:, 1] >= -0.03) & (verts[:, 1] <= 0.10) & \
           (verts[:, 0] >= -0.15) & (verts[:, 0] <= 0.25) & \
           (verts[:, 2] >= -0.28) & (verts[:, 2] <= 0.04) & \
           (verts[:, 2] <= -0.06 + 0.35 * (verts[:, 0] + 0.15)) # Exclude background desk rail

v_all = verts[obj_mask] * scale_factor
c_all = colors[obj_mask]

# Load STLs
stl_usb = os.path.join(stl_dir, 'S10_dual_usb_lighter_replacement.stl')
stl_cubby = os.path.join(stl_dir, 'S10_lighter_cubby_pocket.stl')
m_usb = mesh.Mesh.from_file(stl_usb)
m_cubby = mesh.Mesh.from_file(stl_cubby)

fig = plt.figure(figsize=(20, 14), facecolor='#f8f9fa')

# 1. 3D Scan Overview (Calibrated mm)
ax1 = fig.add_subplot(2, 2, 1, projection='3d')
ax1.scatter(v_all[:, 0], v_all[:, 2], v_all[:, 1], c=c_all/255.0, s=3.0, alpha=0.9)
ax1.set_title("1. Calibrated 3D Scan Point Cloud (1995 Sonoma Sockets + Stanley 10-049)", fontsize=12, fontweight='bold', pad=12)
ax1.set_xlabel("X (Width mm)", labelpad=8)
ax1.set_ylabel("Z (Depth mm)", labelpad=8)
ax1.set_zlabel("Y (Height mm)", labelpad=8)
ax1.view_init(elev=26, azim=-62)
ax1.grid(True, linestyle=':', alpha=0.5)

# 2. Top-Down Orthographic Scan with Scale Annotations
ax2 = fig.add_subplot(2, 2, 2)
ax2.scatter(v_all[:, 0], v_all[:, 2], c=c_all/255.0, s=4.5, alpha=0.85)
ax2.set_title("2. Orthographic Top View & Scale Calibration\nGround Truth: Stanley 10-049 Knife = 107.95 mm (4-1/4\")", fontsize=12, fontweight='bold')
ax2.set_xlabel("X (Width mm)")
ax2.set_ylabel("Z (Depth mm)")
ax2.axis('equal')
ax2.grid(True, linestyle='--', alpha=0.5)

# Annotate knife
ax2.annotate("Stanley 10-049 Knife\n(Scale Standard: 108 mm)", 
             xy=(140, -40), xytext=(100, 10),
             arrowprops=dict(arrowstyle="->", color='#c0392b', lw=2),
             fontsize=10, fontweight='bold', color='#c0392b',
             bbox=dict(boxstyle="round,pad=0.3", fc="#fadbd8", ec="#c0392b", lw=1))

# Annotate lighter / ashtray bracket
ax2.annotate("1995 S10 Cigarette Lighter\n& 12V Socket Housing", 
             xy=(-30, -115), xytext=(-105, -30),
             arrowprops=dict(arrowstyle="->", color='#2980b9', lw=2),
             fontsize=10, fontweight='bold', color='#2980b9',
             bbox=dict(boxstyle="round,pad=0.3", fc="#ebf5fb", ec="#2980b9", lw=1))

# 3. CAD Model: Option A - Dual USB-C Fast Charger Pod
ax3 = fig.add_subplot(2, 2, 3, projection='3d')
normals = m_usb.normals
light_dir = np.array([0.577, 0.577, 0.577])
shade = np.clip(np.dot(normals, light_dir), 0.25, 1.0)
base_color = np.array([0.20, 0.38, 0.60])
face_colors = shade[:, np.newaxis] * base_color

poly3 = Poly3DCollection(m_usb.vectors, facecolors=face_colors, edgecolors='#1a252f', linewidths=0.15)
ax3.add_collection3d(poly3)
ax3.auto_scale_xyz(m_usb.x.flatten(), m_usb.y.flatten(), m_usb.z.flatten())
ax3.set_title("3. CAD Option A: Dual USB-C / PD Fast Charger Bezel\n(Direct Drop-in Replacement for 1994-1997 S10/Sonoma)", fontsize=12, fontweight='bold', pad=12)
ax3.set_xlabel("X (Width mm)", labelpad=8)
ax3.set_ylabel("Y (Height mm)", labelpad=8)
ax3.set_zlabel("Z (Depth mm)", labelpad=8)
ax3.view_init(elev=26, azim=-50)
ax3.grid(True, linestyle=':', alpha=0.5)

# 4. CAD Model: Option B - Mini Storage Cubby / Coin Pocket
ax4 = fig.add_subplot(2, 2, 4, projection='3d')
normals_c = m_cubby.normals
shade_c = np.clip(np.dot(normals_c, light_dir), 0.25, 1.0)
base_color_c = np.array([0.15, 0.55, 0.35])
face_colors_c = shade_c[:, np.newaxis] * base_color_c

poly4 = Poly3DCollection(m_cubby.vectors, facecolors=face_colors_c, edgecolors='#145a32', linewidths=0.15)
ax4.add_collection3d(poly4)
ax4.auto_scale_xyz(m_cubby.x.flatten(), m_cubby.y.flatten(), m_cubby.z.flatten())
ax4.set_title("4. CAD Option B: Direct-Fit Mini Dash Cubby / Pocket\n(Wide-Open Coin, Key & Earbud Storage Vault)", fontsize=12, fontweight='bold', pad=12)
ax4.set_xlabel("X (Width mm)", labelpad=8)
ax4.set_ylabel("Y (Height mm)", labelpad=8)
ax4.set_zlabel("Z (Depth mm)", labelpad=8)
ax4.view_init(elev=26, azim=-50)
ax4.grid(True, linestyle=':', alpha=0.5)

plt.tight_layout()
out_summary = os.path.join(scratch_dir, 'scan_to_cad_engineering_summary.png')
plt.savefig(out_summary, dpi=200)
print(f"Saved refined summary to: {out_summary}")
