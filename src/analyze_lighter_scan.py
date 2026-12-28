import os
import sys
import numpy as np
from PIL import Image

def load_obj_with_texture(obj_path, tex_path):
    print("Loading texture:", tex_path)
    img = Image.open(tex_path).convert('RGB')
    tex_w, tex_h = img.size
    tex_np = np.array(img)

    print("Parsing OBJ:", obj_path)
    verts = []
    uvs = []
    
    # We will accumulate vertex colors
    v_colors = {}
    
    with open(obj_path, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            if line.startswith('v '):
                parts = line.strip().split()
                verts.append([float(parts[1]), float(parts[2]), float(parts[3])])
            elif line.startswith('vt '):
                parts = line.strip().split()
                uvs.append([float(parts[1]), float(parts[2])])
            elif line.startswith('f '):
                parts = line.strip().split()[1:]
                for p in parts:
                    sub = p.split('/')
                    v_idx = int(sub[0]) - 1
                    if len(sub) > 1 and sub[1] != '':
                        vt_idx = int(sub[1]) - 1
                        if v_idx not in v_colors and vt_idx < len(uvs):
                            u, v = uvs[vt_idx]
                            # UV coordinates in OBJ typically have (0,0) at lower-left
                            px = int(np.clip(u * tex_w, 0, tex_w - 1))
                            py = int(np.clip((1.0 - v) * tex_h, 0, tex_h - 1))
                            v_colors[v_idx] = tex_np[py, px][:3]

    verts = np.array(verts, dtype=np.float32)
    colors = np.zeros((len(verts), 3), dtype=np.uint8)
    for idx, c in v_colors.items():
        colors[idx] = c
    
    print(f"Total vertices: {len(verts)}, colored vertices: {len(v_colors)}")
    return verts, colors

def main():
    obj_path = r'C:\Users\v-mariorivas\s10-sonoma-3d-prints\scan_lighter\3DModel.obj'
    tex_path = r'C:\Users\v-mariorivas\s10-sonoma-3d-prints\scan_lighter\3DModel.jpg'
    out_dir = r'C:\Users\v-mariorivas\.gemini\antigravity-cli\brain\cd7e29aa-170b-4700-bc63-134df31b3c9f\scratch'
    os.makedirs(out_dir, exist_ok=True)

    verts, colors = load_obj_with_texture(obj_path, tex_path)
    
    # Save a numpy cache so subsequent analysis is ultra fast
    np.save(os.path.join(out_dir, 'scan_verts.npy'), verts)
    np.save(os.path.join(out_dir, 'scan_colors.npy'), colors)
    print("Saved cache scan_verts.npy and scan_colors.npy")

if __name__ == '__main__':
    main()
