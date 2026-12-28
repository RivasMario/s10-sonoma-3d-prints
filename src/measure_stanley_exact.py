import os
import numpy as np
import matplotlib.pyplot as plt

scratch_dir = r'C:\Users\v-mariorivas\.gemini\antigravity-cli\brain\cd7e29aa-170b-4700-bc63-134df31b3c9f\scratch'
obj_path = r'C:\Users\v-mariorivas\s10-sonoma-3d-prints\scan_lighter\3DModel.obj'
verts_leveled = np.load(os.path.join(scratch_dir, 'verts_leveled.npy'))
colors = np.load(os.path.join(scratch_dir, 'scan_colors.npy'))

# Find vertex indices that map to the Stanley knife texture patch
# In preview_texture: x in [0.75, 0.95], y in [0.20, 0.45]
# Note that in OBJ: y in image is 1 - v. So v in [1 - 0.45, 1 - 0.20] = [0.55, 0.80]
uvs = []
v_uv_map = {}

print("Mapping OBJ UVs to vertices...")
with open(obj_path, 'r', encoding='utf-8', errors='ignore') as f:
    for line in f:
        if line.startswith('vt '):
            parts = line.strip().split()
            uvs.append([float(parts[1]), float(parts[2])])
        elif line.startswith('f '):
            parts = line.strip().split()[1:]
            for p in parts:
                sub = p.split('/')
                v_idx = int(sub[0]) - 1
                if len(sub) > 1 and sub[1] != '':
                    vt_idx = int(sub[1]) - 1
                    if v_idx not in v_uv_map and vt_idx < len(uvs):
                        v_uv_map[v_idx] = uvs[vt_idx]

stanley_v_indices = []
for v_idx, (u, v) in v_uv_map.items():
    # Check if UV falls in Stanley knife region of texture
    if 0.76 <= u <= 0.92 and 0.58 <= v <= 0.78:
        stanley_v_indices.append(v_idx)

stanley_v_indices = np.array(stanley_v_indices)
print(f"Found {len(stanley_v_indices)} vertices matching Stanley texture patch!")

v_stanley = verts_leveled[stanley_v_indices]
c_stanley = colors[stanley_v_indices]

# Let's compute the exact bounding box and principal axes of the knife:
s_mean = np.mean(v_stanley, axis=0)
uu, dd, vv = np.linalg.svd(v_stanley - s_mean)
p_len = vv[0]
p_w = vv[1]
p_t = vv[2]

proj_len = (v_stanley - s_mean) @ p_len
proj_w = (v_stanley - s_mean) @ p_w
proj_t = (v_stanley - s_mean) @ p_t

# Percentiles 0.5 and 99.5 to filter out outliers
l_min, l_max = np.percentile(proj_len, [0.2, 99.8])
knife_scan_len = l_max - l_min

w_min, w_max = np.percentile(proj_w, [1.0, 99.0])
knife_scan_w = w_max - w_min

t_min, t_max = np.percentile(proj_t, [1.0, 99.0])
knife_scan_t = t_max - t_min

print("\n--- EXACT STANLEY 10-049 MEASUREMENTS ---")
print(f"Knife scan length:    {knife_scan_len:.5f} units")
print(f"Knife scan width:     {knife_scan_w:.5f} units")
print(f"Knife scan thickness: {knife_scan_t:.5f} units")

# Ground truth length of Stanley 10-049 knife handle:
# 4-1/4" = 107.95 mm
CALIB_SCALE = 107.95 / knife_scan_len
print(f"\nEXACT CALIBRATED SCALE: {CALIB_SCALE:.4f} mm per scan unit")
print(f"Calibrated Knife Length:    {knife_scan_len * CALIB_SCALE:.2f} mm (Exact target: 107.95 mm)")
print(f"Calibrated Knife Width:     {knife_scan_w * CALIB_SCALE:.2f} mm (Catalog spec: ~28 mm)")
print(f"Calibrated Knife Thickness: {knife_scan_t * CALIB_SCALE:.2f} mm (Catalog spec: ~12 mm)")

# Now plot Stanley knife
plt.figure(figsize=(12, 6))
plt.scatter(proj_len * CALIB_SCALE, proj_w * CALIB_SCALE, c=c_stanley / 255.0, s=15)
plt.title(f"Stanley 10-049 Ground Truth Calibration\nLength: {knife_scan_len * CALIB_SCALE:.1f} mm | Width: {knife_scan_w * CALIB_SCALE:.1f} mm", fontsize=14)
plt.xlabel("Length (mm)", fontsize=12)
plt.ylabel("Width (mm)", fontsize=12)
plt.axis('equal')
plt.grid(True)
plt.tight_layout()
plt.savefig(os.path.join(scratch_dir, 'stanley_uv_calibrated.png'), dpi=200)
print("Saved stanley_uv_calibrated.png")

# Save scale factor to disk for all downstream models
with open(os.path.join(scratch_dir, 'scale_factor.txt'), 'w') as f:
    f.write(str(CALIB_SCALE))
