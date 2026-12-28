import os
import numpy as np

scratch_dir = r'C:\Users\v-mariorivas\.gemini\antigravity-cli\brain\cd7e29aa-170b-4700-bc63-134df31b3c9f\scratch'
obj_path = r'C:\Users\v-mariorivas\s10-sonoma-3d-prints\scan_lighter\3DModel.obj'
verts = np.load(os.path.join(scratch_dir, 'verts_leveled.npy'))

# Find the face / vertex in OBJ that has the UV around (1350/1600, 450/1600)
# u = 1350/1600 = 0.84375, v = 1.0 - 450/1600 = 0.71875
target_u = 1350.0 / 1600.0
target_v = 1.0 - (450.0 / 1600.0)

uvs = []
v_coords = []
min_dist = 1e9
best_v_idx = -1
matching_v_indices = []

with open(obj_path, 'r', encoding='utf-8', errors='ignore') as f:
    for line in f:
        if line.startswith('vt '):
            parts = line.strip().split()
            uvs.append([float(parts[1]), float(parts[2])])
        elif line.startswith('v '):
            parts = line.strip().split()
            v_coords.append([float(parts[1]), float(parts[2]), float(parts[3])])
        elif line.startswith('f '):
            parts = line.strip().split()[1:]
            for p in parts:
                sub = p.split('/')
                v_idx = int(sub[0]) - 1
                if len(sub) > 1 and sub[1] != '':
                    vt_idx = int(sub[1]) - 1
                    if vt_idx < len(uvs):
                        u, v = uvs[vt_idx]
                        dist = (u - target_u)**2 + (v - target_v)**2
                        if dist < 0.02**2:
                            matching_v_indices.append(v_idx)
                        if dist < min_dist:
                            min_dist = dist
                            best_v_idx = v_idx

print(f"Best v_idx: {best_v_idx}, min UV dist: {np.sqrt(min_dist):.4f}")
print(f"Number of matching vertices near 'STANLEY': {len(matching_v_indices)}")

if matching_v_indices:
    matching_v_indices = list(set(matching_v_indices))
    pts = verts[matching_v_indices]
    print("3D Leveled Coordinates of 'STANLEY' text vertices:")
    print("X range:", np.min(pts[:, 0]), np.max(pts[:, 0]))
    print("Y range:", np.min(pts[:, 1]), np.max(pts[:, 1]))
    print("Z range:", np.min(pts[:, 2]), np.max(pts[:, 2]))
    print("Centroid:", np.mean(pts, axis=0))
