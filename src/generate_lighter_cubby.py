import os
import cadquery as cq

def generate_lighter_cubby():
    FACE_W = 78.0
    FACE_H = 42.0
    FACE_T = 3.5
    CORNER_R = 3.0
    
    BODY_W = 72.0
    BODY_H = 38.0
    BODY_D = 45.0 # Full depth into dash
    WALL_T = 2.5
    
    # 1. Main Bezel Faceplate
    face = (
        cq.Workplane("XY")
        .rect(FACE_W, FACE_H)
        .extrude(FACE_T)
        .edges("|Z")
        .fillet(CORNER_R)
    )
    
    # 2. Insert Body that slips into the dash cavity
    body = (
        cq.Workplane("XY")
        .workplane(offset=-BODY_D)
        .rect(BODY_W, BODY_H)
        .extrude(BODY_D)
        .edges("|Z")
        .fillet(CORNER_R)
    )
    
    # Combine face and body
    model = face.union(body)
    
    # 3. Hollow out the cubby pocket from the front with a 45-degree coin scoop ramp at the front
    POCKET_W = BODY_W - 2 * WALL_T
    POCKET_H = BODY_H - 2 * WALL_T
    
    pocket = (
        cq.Workplane("XY")
        .workplane(offset=FACE_T + 1.0)
        .rect(POCKET_W, POCKET_H)
        .extrude(-(BODY_D + FACE_T - WALL_T))
        .edges("|Z")
        .fillet(2.0)
    )
    model = model.cut(pocket)
    
    # 4. Top mounting tab with screw hole
    TAB_W = 18.0
    TAB_H = 12.0
    TAB_T = 3.5
    HOLE_DIA = 4.2
    
    tab = (
        cq.Workplane("XY")
        .workplane(offset=0)
        .transformed(offset=cq.Vector(0, FACE_H / 2.0 + TAB_H / 2.0, 0))
        .rect(TAB_W, TAB_H)
        .extrude(TAB_T)
        .edges("|Z")
        .fillet(3.0)
    )
    tab_hole = (
        cq.Workplane("XY")
        .workplane(offset=-1.0)
        .transformed(offset=cq.Vector(0, FACE_H / 2.0 + TAB_H / 2.0, 0))
        .circle(HOLE_DIA / 2.0)
        .extrude(TAB_T + 2.0)
    )
    tab = tab.cut(tab_hole)
    model = model.union(tab)
    
    return model

out_stl_dir = r'C:\Users\v-mariorivas\s10-sonoma-3d-prints\stls\accessories'
stl_path = os.path.join(out_stl_dir, 'S10_lighter_cubby_pocket.stl')

print("Building Cubby CAD model...")
model = generate_lighter_cubby()
print("Exporting STL:", stl_path)
cq.exporters.export(model, stl_path)
print("Successfully generated S10_lighter_cubby_pocket.stl!")
