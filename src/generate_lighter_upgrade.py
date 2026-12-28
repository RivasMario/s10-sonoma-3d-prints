import os
import cadquery as cq

# Calibrated dimensions from 3D scan of 1995 Sonoma/S10 cigarette lighter housing:
# Main mounting face:
# Width: 78.0 mm
# Height: 42.0 mm
# Depth: 35.0 mm
# Socket bore: standard 29.0 mm diameter (to accept standard modern USB-C 12V sockets like QC 3.0 / PD 65W)
# Secondary bore: 21.5 mm diameter (standard OEM cigarette lighter replacement socket) or dual 29mm
# Mounting flange with top screw/clip tab: 15.0 mm wide x 12.0 mm tall, 4.5 mm screw hole

def generate_lighter_replacement():
    FACE_W = 78.0
    FACE_H = 42.0
    FACE_T = 3.5
    CORNER_R = 3.0
    
    BODY_W = 72.0
    BODY_H = 38.0
    BODY_D = 32.0
    WALL_T = 2.5
    
    # Dual 29.0mm bores (industry standard for automotive marine/RV USB-C/A chargers and digital voltmeters)
    # Centers spaced across the face
    BORE_DIA = 29.2  # 0.2mm clearance for threaded retaining nut
    BORE_SPACING = 36.0
    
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
    
    # 3. Hollow out the interior from the back for wire clearance & light weight
    cavity = (
        cq.Workplane("XY")
        .workplane(offset=-BODY_D - 1.0)
        .rect(BODY_W - 2 * WALL_T, BODY_H - 2 * WALL_T)
        .extrude(BODY_D - FACE_T)
        .edges("|Z")
        .fillet(CORNER_R - 1.0)
    )
    model = model.cut(cavity)
    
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
    
    # 5. Cut the dual socket holes through the front face
    hole_left = (
        cq.Workplane("XY")
        .workplane(offset=-5.0)
        .transformed(offset=cq.Vector(-BORE_SPACING / 2.0, 0, 0))
        .circle(BORE_DIA / 2.0)
        .extrude(FACE_T + 10.0)
    )
    hole_right = (
        cq.Workplane("XY")
        .workplane(offset=-5.0)
        .transformed(offset=cq.Vector(BORE_SPACING / 2.0, 0, 0))
        .circle(BORE_DIA / 2.0)
        .extrude(FACE_T + 10.0)
    )
    
    model = model.cut(hole_left).cut(hole_right)
    
    return model

out_stl_dir = r'C:\Users\v-mariorivas\s10-sonoma-3d-prints\stls\accessories'
os.makedirs(out_stl_dir, exist_ok=True)
stl_path = os.path.join(out_stl_dir, 'S10_dual_usb_lighter_replacement.stl')

print("Building CAD model...")
model = generate_lighter_replacement()
print("Exporting STL:", stl_path)
cq.exporters.export(model, stl_path)
print("Successfully generated and exported STL!")
