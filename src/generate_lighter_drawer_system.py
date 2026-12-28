import os
import cadquery as cq

# =============================================================================
# 1995 GMC Sonoma / Chevy S10 Dashboard Lighter-to-Drawer Conversion System
# Calibrated from 3D photogrammetry scan of OEM socket assembly (Stanley knife scale)
# =============================================================================

OUT_STL_DIR = r'C:\Users\v-mariorivas\s10-sonoma-3d-prints\stls\accessories'
os.makedirs(OUT_STL_DIR, exist_ok=True)

def generate_drawer_system():
    # -------------------------------------------------------------------------
    # PART 1: RECEIVER SLEEVE (Dash-Mounted Housing)
    # -------------------------------------------------------------------------
    SLEEVE_OUT_W = 72.0
    SLEEVE_OUT_H = 38.0
    SLEEVE_DEPTH = 50.0
    BEZEL_W = 78.0
    BEZEL_H = 42.0
    BEZEL_T = 3.5
    WALL_T = 2.4
    
    # Inner tunnel for drawer box:
    TUNNEL_W = SLEEVE_OUT_W - 2 * WALL_T  # 67.2 mm
    TUNNEL_H = SLEEVE_OUT_H - 2 * WALL_T  # 33.2 mm
    
    # Internal guide rail channel dimensions (left & right sides)
    RAIL_CH_W = 2.6   # recessed 2.6 mm into sidewall
    RAIL_CH_H = 4.5   # height of slot
    
    # 1. Main outer sleeve body
    sleeve_body = (
        cq.Workplane("XY")
        .workplane(offset=-SLEEVE_DEPTH)
        .rect(SLEEVE_OUT_W, SLEEVE_OUT_H)
        .extrude(SLEEVE_DEPTH)
        .edges("|Z")
        .fillet(2.5)
    )
    
    # 2. Outer perimeter bezel flange (seats flush against dash fascia)
    sleeve_bezel = (
        cq.Workplane("XY")
        .rect(BEZEL_W, BEZEL_H)
        .extrude(BEZEL_T)
        .edges("|Z")
        .fillet(3.0)
    )
    sleeve = sleeve_bezel.union(sleeve_body)
    
    # 3. Top factory mounting tab (matches OEM GM 4.2mm screw clip boss)
    TAB_W = 18.0
    TAB_H = 12.0
    TAB_T = 3.5
    HOLE_DIA = 4.2
    
    tab = (
        cq.Workplane("XY")
        .transformed(offset=cq.Vector(0, BEZEL_H / 2.0 + TAB_H / 2.0, 0))
        .rect(TAB_W, TAB_H)
        .extrude(TAB_T)
        .edges("|Z")
        .fillet(3.0)
    )
    tab_hole = (
        cq.Workplane("XY")
        .workplane(offset=-1.0)
        .transformed(offset=cq.Vector(0, BEZEL_H / 2.0 + TAB_H / 2.0, 0))
        .circle(HOLE_DIA / 2.0)
        .extrude(TAB_T + 2.0)
    )
    tab = tab.cut(tab_hole)
    sleeve = sleeve.union(tab)
    
    # 4. Hollow out main drawer tunnel (leaves 2.5mm rear stop wall)
    tunnel = (
        cq.Workplane("XY")
        .workplane(offset=BEZEL_T + 1.0)
        .rect(TUNNEL_W, TUNNEL_H)
        .extrude(-(SLEEVE_DEPTH + BEZEL_T - 2.5))
        .edges("|Z")
        .fillet(1.2)
    )
    sleeve = sleeve.cut(tunnel)
    
    # 5. Left & right guide rail grooves in tunnel interior walls
    # Positioned at vertical center Y=0
    rail_ch_l = (
        cq.Workplane("XY")
        .workplane(offset=BEZEL_T + 1.0)
        .transformed(offset=cq.Vector(-TUNNEL_W / 2.0 - RAIL_CH_W / 2.0 + 0.05, 0, 0))
        .rect(RAIL_CH_W + 0.1, RAIL_CH_H)
        .extrude(-(SLEEVE_DEPTH + BEZEL_T - 3.5))
    )
    rail_ch_r = (
        cq.Workplane("XY")
        .workplane(offset=BEZEL_T + 1.0)
        .transformed(offset=cq.Vector(TUNNEL_W / 2.0 + RAIL_CH_W / 2.0 - 0.05, 0, 0))
        .rect(RAIL_CH_W + 0.1, RAIL_CH_H)
        .extrude(-(SLEEVE_DEPTH + BEZEL_T - 3.5))
    )
    sleeve = sleeve.cut(rail_ch_l).cut(rail_ch_r)
    
    # 6. Rear pass-through slot for optional charging wire / ventilation
    rear_port = (
        cq.Workplane("XY")
        .workplane(offset=-SLEEVE_DEPTH - 1.0)
        .rect(22.0, 10.0)
        .extrude(6.0)
    )
    sleeve = sleeve.cut(rear_port)

    # -------------------------------------------------------------------------
    # PART 2: SLIDE-OUT DRAWER VAULT (Storage Tray)
    # -------------------------------------------------------------------------
    # Clearances: 0.4mm horizontal, 0.4mm vertical per side
    DRAWER_W = TUNNEL_W - 0.8         # 66.4 mm outer width
    DRAWER_H = TUNNEL_H - 0.8         # 32.4 mm outer height
    DRAWER_DEPTH = SLEEVE_DEPTH - 4.0 # 46.0 mm deep
    DRAWER_WALL = 2.4                 # 2.4 mm rigid perimeter wall
    DRAWER_FLOOR = 2.5                # 2.5 mm solid floor
    
    # Front Faceplate (flush aesthetic closure matching dash lines)
    FACE_W = 67.0
    FACE_H = 33.0
    FACE_T = 4.0
    
    # 1. Main drawer outer block (slides into tunnel)
    drawer_body = (
        cq.Workplane("XY")
        .workplane(offset=-DRAWER_DEPTH)
        .rect(DRAWER_W, DRAWER_H)
        .extrude(DRAWER_DEPTH)
        .edges("|Z")
        .fillet(1.5)
    )
    
    # 2. Front faceplate
    drawer_face = (
        cq.Workplane("XY")
        .rect(FACE_W, FACE_H)
        .extrude(FACE_T)
        .edges("|Z")
        .fillet(1.8)
    )
    drawer = drawer_face.union(drawer_body)
    
    # 3. Bilateral glide rails (protrude on sides to slide in sleeve channels)
    RAIL_PROJ = 2.0   # 2.0 mm into the 2.6 mm sleeve slot (0.6 mm clearance)
    RAIL_THICK = 3.6  # 3.6 mm height in the 4.5 mm sleeve slot (0.9 mm clearance)
    RAIL_LEN = DRAWER_DEPTH - 4.0
    
    rail_l = (
        cq.Workplane("XY")
        .workplane(offset=-DRAWER_DEPTH + 1.0)
        .transformed(offset=cq.Vector(-DRAWER_W / 2.0 - RAIL_PROJ / 2.0 + 0.1, 0, 0))
        .rect(RAIL_PROJ + 0.2, RAIL_THICK)
        .extrude(RAIL_LEN)
    )
    rail_r = (
        cq.Workplane("XY")
        .workplane(offset=-DRAWER_DEPTH + 1.0)
        .transformed(offset=cq.Vector(DRAWER_W / 2.0 + RAIL_PROJ / 2.0 - 0.1, 0, 0))
        .rect(RAIL_PROJ + 0.2, RAIL_THICK)
        .extrude(RAIL_LEN)
    )
    drawer = drawer.union(rail_l).union(rail_r)
    
    # 4. TOP-OPEN STORAGE TRAY CAVITY (Completely solid floor and walls, open top)
    CAVITY_W = DRAWER_W - 2 * DRAWER_WALL  # 61.6 mm wide
    CAVITY_L = DRAWER_DEPTH - 2 * DRAWER_WALL # 41.2 mm long
    # Floor is at Y = -DRAWER_H/2 + DRAWER_FLOOR = -16.2 + 2.5 = -13.7 mm
    # Top is open past +DRAWER_H/2 (+16.2 mm) up to +19.0 mm
    CAVITY_H = 19.0 - (-13.7) # 32.7 mm tall
    cavity_y_center = (-13.7 + 19.0) / 2.0 # +2.65 mm
    cavity_z_center = -(DRAWER_WALL + CAVITY_L / 2.0) # -23.0 mm
    
    tray_cut = (
        cq.Workplane("XY")
        .workplane(offset=cavity_z_center)
        .transformed(offset=cq.Vector(0, cavity_y_center, 0))
        .box(CAVITY_W, CAVITY_H, CAVITY_L)
    )
    drawer = drawer.cut(tray_cut)
    
    # 5. OEM-Style Integrated Finger Pull Handle:
    # A sleek, ergonomic, chamfered pull bar centered on the front faceplate
    # Protrudes 3.5mm forward, 34mm wide, 11mm tall, with finger groove undercut
    HANDLE_W = 34.0
    HANDLE_H = 11.0
    HANDLE_T = 3.5
    
    handle = (
        cq.Workplane("XY")
        .workplane(offset=FACE_T)
        .transformed(offset=cq.Vector(0, -1.0, 0))
        .rect(HANDLE_W, HANDLE_H)
        .extrude(HANDLE_T)
        .edges("|Z")
        .fillet(2.5)
    )
    
    # Finger undercut groove under the handle for effortless pull action
    handle_groove = (
        cq.Workplane("XY")
        .workplane(offset=FACE_T)
        .transformed(offset=cq.Vector(0, -1.0 - HANDLE_H / 2.0 + 1.2, 0))
        .rect(HANDLE_W - 4.0, 2.5)
        .extrude(HANDLE_T + 0.1)
        .edges("|Z")
        .fillet(1.0)
    )
    handle = handle.cut(handle_groove)
    
    # Three horizontal tactile traction ribs on the front face of the handle
    for i in [-2.5, 0.0, 2.5]:
        rib = (
            cq.Workplane("XY")
            .workplane(offset=FACE_T + HANDLE_T)
            .transformed(offset=cq.Vector(0, -1.0 + i, 0))
            .rect(22.0, 1.2)
            .extrude(0.8)
            .edges("|Z")
            .fillet(0.4)
        )
        handle = handle.union(rib)
        
    drawer = drawer.union(handle)
    
    return sleeve, drawer

if __name__ == "__main__":
    print("Generating refined CAD models...")
    sleeve, drawer = generate_drawer_system()
    
    sleeve_path = os.path.join(OUT_STL_DIR, 'S10_lighter_replacement_sleeve.stl')
    drawer_path = os.path.join(OUT_STL_DIR, 'S10_lighter_slide_drawer.stl')
    
    print(f"Exporting: {sleeve_path}")
    cq.exporters.export(sleeve, sleeve_path)
    
    print(f"Exporting: {drawer_path}")
    cq.exporters.export(drawer, drawer_path)
    
    print("Export complete!")
