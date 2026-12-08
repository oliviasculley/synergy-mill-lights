"""Limit switch for the receiving leaf of the glass door.

The plate sticks to the OUTSIDE face of the leaf that receives the lock.
A stainless strip is bent, then slotted into a small arm. One 90 degree bend
turns the end down into the gap between the two doors. It does not enter the
pocket. The door's tongue flips up through that gap and lifts the strip.

The hinge pin is a scrap of 1.75 mm filament running LEFT TO RIGHT, across
the face, parallel to the ground. The gap end is a closed seat deep enough
to hold the tip. The glass end is a pocket open toward the viewer, only as
tall as the filament.
Facing the outside of the door, the arm rocks up
and down. It does not sweep across the face.

Coordinates, millimetres:
  origin  outside corner where the receiving stile meets the other door,
          at the rest height of the feeler
  +X      across the outside face, away from the gap, toward the glass
          (left to right when you face the outside of this leaf)
  +Y      up
  +Z      out from the outside face, away from the door
Printed parts start at z = 0. The gap is x < 0. The pocket is a recess in
the meeting edge (x > 0, z < 0) and stays empty.

Edit the Parameters spreadsheet, then run RebuildSynergyDoor.
"""

from __future__ import annotations

import math
import os

import FreeCAD as App
import Part

try:
    import FreeCADGui
except ImportError:
    FreeCADGui = None

HERE = os.path.dirname(os.path.abspath(__file__))
EXPORT_DIR = os.path.join(HERE, "export")
DOC_PATH = os.path.join(HERE, "synergy-door.FCStd")

PETG = (0.92, 0.46, 0.12)
PETG_DARK = (0.55, 0.24, 0.06)
SILVER = (0.78, 0.79, 0.82)
STEEL = (0.45, 0.47, 0.50)
RUBBER = (0.95, 0.78, 0.12)
BLACK = (0.06, 0.06, 0.07)
BLUE = (0.08, 0.22, 0.55)
RELAY = (0.10, 0.32, 0.62)
USB = (0.75, 0.76, 0.78)
STILE = (0.07, 0.07, 0.08)
GLASS = (0.62, 0.78, 0.86)
TONGUE = (0.30, 0.32, 0.34)
FOAM = (0.90, 0.90, 0.86)
PIN = (0.95, 0.95, 0.90)

# name, default, unit, group, status, what it does
PARAMS = [
    ("stile_width_mm", 50.4, "mm", "Door", "MEASURED",
     "Painted metal face of the receiving stile. Caliper on the metal only, about 50.4 mm."),
    ("side_margin_mm", 1.5, "mm", "Door", "CHOICE",
     "The plate stays this far in from each long edge of the metal."),
    ("stile_depth_mm", 28.0, "mm", "Door", "GUESS",
     "Outside face to inside face. The drawing only needs this so the gap has depth."),
    ("meeting_gap_mm", 8.0, "mm", "Door", "GUESS",
     "Clear gap between the two leaves, fuzzy strip included. The bent ruler has to live here."),
    ("tongue_travel_mm", 35.0, "mm", "Tongue", "SOFT",
     "How far the door's own tongue rises into the pocket. The ruler does not travel this far."),
    ("tongue_height_mm", 22.0, "mm", "Tongue", "GUESS",
     "Height of the tongue body. While any of it is beside the ruler, it holds the switch on."),
    ("tongue_reach_mm", 3.2, "mm", "Tongue", "GUESS",
     "How far the tongue sticks across the gap toward the receiving stile."),
    ("swing_deg", 20.0, "deg", "Arm", "CHOICE",
     "How far the arm rocks up about the left-right pin. The tongue holds it there."),
    ("hinge_x_mm", 22.0, "mm", "Arm", "CHOICE",
     "Middle of the filament pin, measured from the meeting edge across the face."),
    ("hinge_y_mm", 0.0, "mm", "Arm", "CHOICE",
     "Height of the left-right pin. The feeler hangs below this and rocks up."),
    ("filament_mm", 1.75, "mm", "Arm", "CHOICE",
     "Printer filament used as the hinge pin. The pin runs left to right."),
    ("ruler_thick_mm", 0.71, "mm", "Ruler", "MEASURED",
     "Strip thickness. Dial 0.028 inch, beam on zero. About 0.71 mm."),
    ("ruler_width_mm", 20.3, "mm", "Ruler", "MEASURED",
     "Strip width. Dial on zero, beam on 0.800 inch. About 20.3 mm."),
    ("ruler_into_gap_mm", 14.0, "mm", "Ruler", "CHOICE",
     "How far the bent end reaches into the gap, measured from the outside face."),
    ("ruler_slide_mm", 0.0, "mm", "Ruler", "CHOICE",
     "Slide the strip in its slots. Negative moves the bend closer to the gap. Limit is about +/-3 mm."),
    ("switch_slide_x_mm", 0.0, "mm", "Switch", "CHOICE",
     "Moves the switch and its two holes out from the door. Positive opens the gap at the lever. There is no slot."),
    ("switch_slide_y_mm", 0.0, "mm", "Switch", "CHOICE",
     "Moves the switch and its two holes up the door. The lever still hangs down to the finger."),
    ("switch_travel_mm", 12.0, "mm", "Switch", "CHOICE",
     "Clamp on those two offsets. The block has two round holes, not a window."),
    ("esp_length_mm", 34.2, "mm", "Board", "CHOICE",
     "WeMos D1 mini length, antenna end included. Amazon B081PX9YFV."),
    ("esp_width_mm", 25.6, "mm", "Board", "CHOICE",
     "WeMos D1 mini width across the pin rows."),
    ("relay_length_mm", 50.0, "mm", "Board", "CHOICE",
     "AZKO 1-channel relay, Amazon B09G6H7JDT. The listing says 50 x 26 x 18.5 mm."),
    ("relay_width_mm", 26.0, "mm", "Board", "CHOICE",
     "Width of that relay board. The long side runs across the face."),
    ("relay_height_mm", 18.5, "mm", "Board", "CHOICE",
     "Overall height of that module, relay body included. The cradle leaves the relay and the screw terminals clear."),
    ("plate_thickness_mm", 3.6, "mm", "Plate", "CHOICE",
     "Deck the hinge and the boards stand on. The flat plate is 2.7 mm. Dropping this cell drops the pin, and the band then holds the feeler up."),
    ("corner_radius_mm", 2.5, "mm", "Plate", "CHOICE",
     "Rounded corners of the plate."),
]


def default_params():
    return {name: value for name, value, _u, _g, _s, _d in PARAMS}


def _qty(raw):
    if hasattr(raw, "Value"):
        return float(raw.Value)
    text = str(raw).strip()
    if not text:
        return 0.0
    return float(text.split()[0])


def _v(x, y, z):
    return App.Vector(float(x), float(y), float(z))


def _box(x0, y0, z0, x1, y1, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, _v(x0, y0, z0))


def _fuse(shapes):
    acc = shapes[0]
    for shape in shapes[1:]:
        acc = acc.fuse(shape)
    try:
        acc = acc.removeSplitter()
    except Exception:
        pass
    return acc


def _cyl_z(x, y, z0, z1, radius):
    return Part.makeCylinder(radius, z1 - z0, _v(x, y, z0), _v(0, 0, 1))


def _hex(x, y, z0, z1, across_flats):
    radius = across_flats / math.sqrt(3.0)
    prism = Part.makeCylinder(radius, z1 - z0, _v(x, y, z0), _v(0, 0, 1), 360)
    # Six flats. makeCylinder's angle argument does not make a hex, so polygon.
    pts = []
    for i in range(6):
        ang = math.radians(60 * i + 30)
        pts.append(_v(x + radius * math.cos(ang), y + radius * math.sin(ang), z0))
    pts.append(pts[0])
    wire = Part.makePolygon(pts)
    face = Part.Face(wire)
    solid = face.extrude(_v(0, 0, z1 - z0))
    return solid


def _slot_x(x_mid, y, z0, z1, half_len, radius):
    """Capsule slot along X, screw axis along Z."""
    x0 = x_mid - half_len
    x1 = x_mid + half_len
    core = _box(x0, y - radius, z0, x1, y + radius, z1)
    c0 = _cyl_z(x0, y, z0 - 0.1, z1 + 0.1, radius)
    c1 = _cyl_z(x1, y, z0 - 0.1, z1 + 0.1, radius)
    return _fuse([core, c0, c1])


def _slot_y(x, y_mid, z0, z1, half_len, radius):
    y0 = y_mid - half_len
    y1 = y_mid + half_len
    core = _box(x - radius, y0, z0, x + radius, y1, z1)
    c0 = _cyl_z(x, y0, z0 - 0.1, z1 + 0.1, radius)
    c1 = _cyl_z(x, y1, z0 - 0.1, z1 + 0.1, radius)
    return _fuse([core, c0, c1])


def _rounded_prism(x0, y0, x1, y1, radius, z0, z1):
    r = min(float(radius), (x1 - x0) / 2.0 - 0.05, (y1 - y0) / 2.0 - 0.05)
    if r < 0.4:
        return _box(x0, y0, z0, x1, y1, z1)

    def arc(cx, cy, a0, a1):
        circle = Part.Circle(_v(cx, cy, 0), _v(0, 0, 1), r)
        return Part.ArcOfCircle(circle, math.radians(a0), math.radians(a1)).toShape()

    edges = [
        Part.LineSegment(_v(x0 + r, y0, 0), _v(x1 - r, y0, 0)).toShape(),
        arc(x1 - r, y0 + r, -90, 0),
        Part.LineSegment(_v(x1, y0 + r, 0), _v(x1, y1 - r, 0)).toShape(),
        arc(x1 - r, y1 - r, 0, 90),
        Part.LineSegment(_v(x1 - r, y1, 0), _v(x0 + r, y1, 0)).toShape(),
        arc(x0 + r, y1 - r, 90, 180),
        Part.LineSegment(_v(x0, y1 - r, 0), _v(x0, y0 + r, 0)).toShape(),
        arc(x0 + r, y0 + r, 180, 270),
    ]
    face = Part.Face(Part.Wire(edges))
    solid = face.extrude(_v(0, 0, z1 - z0))
    solid.translate(_v(0, 0, z0))
    return solid


def _extrude_x(x0, x1, pts):
    """Extrude a YZ polygon along +X. pts are (y, z) pairs, in order."""
    wire = [_v(x0, y, z) for y, z in pts]
    wire.append(wire[0])
    face = Part.Face(Part.makePolygon(wire))
    return face.extrude(_v(x1 - x0, 0, 0))


def _rot_x(y, z, hy, hz, deg):
    """Right-hand about +X. Positive lifts a point that sits closer to the door than the pin."""
    a = math.radians(deg)
    dy = y - hy
    dz = z - hz
    return (
        hy + dy * math.cos(a) - dz * math.sin(a),
        hz + dy * math.sin(a) + dz * math.cos(a),
    )


def _spin_x(shape, hy, hz, deg):
    spun = shape.copy()
    spun.rotate(_v(0, hy, hz), _v(1, 0, 0), deg)
    return spun


def _cyl_x(x0, x1, y, z, radius):
    return Part.makeCylinder(radius, x1 - x0, _v(x0, y, z), _v(1, 0, 0))


def _edges_in(shape, bounds, kinds=("Part::GeomLine",)):
    x0, y0, z0, x1, y1, z1 = bounds
    found = []
    for edge in shape.Edges:
        # A sphere seam has no curve type. Touching it aborts the rebuild.
        try:
            kind = edge.Curve.TypeId
        except Exception:
            continue
        if kind not in kinds:
            continue
        if edge.Length < 1.0:
            continue
        mid = edge.CenterOfMass
        if x0 <= mid.x <= x1 and y0 <= mid.y <= y1 and z0 <= mid.z <= z1:
            found.append(edge)
    return found


def _fillet_zone(shape, radius, bounds):
    """Round straight edges in a zone. A failed fillet is skipped, not left sharp on purpose."""
    def collect(shp):
        return _edges_in(shp, bounds)

    edges = collect(shape)
    if not edges:
        return shape
    try:
        got = shape.makeFillet(radius, edges)
        if got.isValid() and got.Solids:
            return got
    except Exception as exc:
        print("fillet zone failed", exc)
    current = shape
    for axis in ((_v(1, 0, 0)), _v(0, 1, 0), _v(0, 0, 1)):
        group = []
        for edge in collect(current):
            if len(edge.Vertexes) < 2:
                continue
            direction = edge.Vertexes[-1].Point.sub(edge.Vertexes[0].Point)
            if direction.Length < 1e-6:
                continue
            if abs(direction.normalize().dot(axis)) > 0.85:
                group.append(edge)
        if not group:
            continue
        try:
            got = current.makeFillet(radius, group)
            if got.isValid() and got.Solids:
                current = got
        except Exception as exc:
            print("fillet axis failed", exc)
    return current


def _lip_wedge(x0, x1, y_root, y_tip, z_root, z_top):
    """Lip from y_root toward y_tip. The underside rises at 45 degrees."""
    span = max(0.8, abs(y_tip - y_root))
    z_under = z_root + span
    z_hi = max(z_top, z_under + 1.6)
    pts = [
        _v(x0, y_root, z_root),
        _v(x0, y_tip, z_under),
        _v(x0, y_tip, z_hi),
        _v(x0, y_root, z_hi),
        _v(x0, y_root, z_root),
    ]
    face = Part.Face(Part.makePolygon(pts))
    return face.extrude(_v(x1 - x0, 0, 0))


def _sample_arc(cy, cz, radius, a0, a1, n=8):
    pts = []
    steps = max(int(n), 2)
    for i in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * i / float(steps))
        pts.append((cy + radius * math.cos(a), cz + radius * math.sin(a)))
    return pts


def _extrude_yz(x0, x1, pts):
    """Solid from a polyline in the YZ plane. pts are (y, z), not closed."""
    vecs = [_v(x0, y, z) for y, z in pts]
    vecs.append(vecs[0])
    face = Part.Face(Part.makePolygon(vecs))
    return face.extrude(_v(x1 - x0, 0, 0))


def _extrude_y(y0, y1, pts):
    """Extrude an XZ polygon along +Y. pts are (x, z), in order."""
    vecs = [_v(x, y0, z) for x, z in pts]
    vecs.append(vecs[0])
    face = Part.Face(Part.makePolygon(vecs))
    return face.extrude(_v(0, y1 - y0, 0))


def _extrude_z(z0, z1, pts):
    """Extrude an XY polygon along +Z. pts are (x, y), in order."""
    vecs = [_v(x, y, z0) for x, y in pts]
    vecs.append(vecs[0])
    face = Part.Face(Part.makePolygon(vecs))
    return face.extrude(_v(0, 0, z1 - z0))


def _arc_between(a, b, radius, n, bulge):
    """Points on the short arc from a to b. The arc bulges toward `bulge`."""
    ax, az = a
    bx, bz = b
    dx, dz = bx - ax, bz - az
    chord = math.hypot(dx, dz)
    half = chord / 2.0
    if radius < half + 0.2:
        radius = half + 0.2
    dist = math.sqrt(radius * radius - half * half)
    mx, mz = (ax + bx) / 2.0, (az + bz) / 2.0
    px, pz = -dz / chord, dx / chord
    centers = (
        (mx + px * dist, mz + pz * dist),
        (mx - px * dist, mz - pz * dist),
    )
    # The arc sits opposite the center, so the center is away from the bulge.
    def toward_bulge(c):
        return (c[0] - mx) * bulge[0] + (c[1] - mz) * bulge[1]
    cx, cz = min(centers, key=toward_bulge)
    a0 = math.atan2(az - cz, ax - cx)
    a1 = math.atan2(bz - cz, bx - cx)
    sweep = (a1 - a0 + math.pi) % (2.0 * math.pi) - math.pi
    pts = []
    steps = max(int(n), 2)
    for i in range(steps + 1):
        t = a0 + sweep * i / float(steps)
        pts.append((cx + radius * math.cos(t), cz + radius * math.sin(t)))
    return pts


def _cyl_y(y0, y1, x, z, radius):
    return Part.makeCylinder(radius, y1 - y0, _v(x, y0, z), _v(0, 1, 0))


def _fillet_out_x(x0, x1, y0, z0, radius, y_dir, z_dir):
    """Quarter-round added in a crook. y_dir and z_dir point into the empty side.

    The arc is tangent to both faces. The blank overlaps the solid so the fuse
    is a real volume, not a face kiss.
    """
    cy = y0 + y_dir * radius
    cz = z0 + z_dir * radius
    disk = _cyl_x(x0 - 0.2, x1 + 0.2, cy, cz, radius + 0.02)
    bite = 0.45
    if y_dir > 0:
        ya, yb = y0 - bite, y0 + radius
    else:
        ya, yb = y0 - radius, y0 + bite
    if z_dir > 0:
        za, zb = z0 - bite, z0 + radius
    else:
        za, zb = z0 - radius, z0 + bite
    return _box(x0, ya, za, x1, yb, zb).cut(disk)


def _cove_x(x0, x1, y0, z0, radius, y_dir, z_dir):
    """Quarter-round in the corner at (y0, z0). y_dir/z_dir point into the empty side."""
    cy = y0 - y_dir * radius
    cz = z0 - z_dir * radius
    disk = _cyl_x(x0, x1, cy, cz, radius)
    bite = 0.5
    if y_dir > 0:
        ya, yb = y0 - bite, y0 + radius + 0.3
    else:
        ya, yb = y0 - radius - 0.3, y0 + bite
    if z_dir > 0:
        za, zb = z0 - bite, z0 + radius + 0.3
    else:
        za, zb = z0 - radius - 0.3, z0 + bite
    return disk.common(_box(x0 - 0.3, ya, za, x1 + 0.3, yb, zb))


def _cove_y(y0, y1, x0, z0, radius, x_dir, z_dir):
    """Quarter-round in the corner at (x0, z0), running along Y."""
    cx = x0 - x_dir * radius
    cz = z0 - z_dir * radius
    disk = _cyl_y(y0, y1, cx, cz, radius)
    bite = 0.5
    if x_dir > 0:
        xa, xb = x0 - bite, x0 + radius + 0.3
    else:
        xa, xb = x0 - radius - 0.3, x0 + bite
    if z_dir > 0:
        za, zb = z0 - bite, z0 + radius + 0.3
    else:
        za, zb = z0 - radius - 0.3, z0 + bite
    return disk.common(_box(xa, y0 - 0.3, za, xb, y1 + 0.3, zb))


def _dedupe_pts(pts, tol=0.04):
    clean = []
    for pt in pts:
        if clean and abs(clean[-1][0] - pt[0]) < tol and abs(clean[-1][1] - pt[1]) < tol:
            continue
        clean.append(pt)
    if len(clean) > 2 and abs(clean[0][0] - clean[-1][0]) < tol and abs(clean[0][1] - clean[-1][1]) < tol:
        clean.pop()
    return clean


def _ypair(y_a, y_b):
    return (y_a, y_b) if y_a < y_b else (y_b, y_a)


def _groove_fillet(x, y, z_face, neck_r, fillet_r, z_sign):
    """Quarter-round where the neck meets a flange, revolved around the spool.

    z_sign +1: the flange is below z_face and the groove is above it.
    z_sign -1: the flange is above z_face and the groove is below it.

    The profile is the curved pocket in the corner plus a bite into each wall.
    A torus slice was the wrong half and left a square collar.
    """
    bite = 0.25
    s = 1.0 if z_sign > 0 else -1.0
    # Arc from the neck wall to the flange face. Midpoint is the point of
    # the quarter closest to the sharp corner.
    a = _v(x + neck_r, y, z_face + s * fillet_r)
    b = _v(x + neck_r + fillet_r, y, z_face)
    mid = _v(
        x + neck_r + fillet_r * (1.0 - math.cos(math.pi / 4.0)),
        y,
        z_face + s * fillet_r * (1.0 - math.sin(math.pi / 4.0)),
    )
    arc = Part.Arc(a, mid, b).toShape()
    span = arc.LastParameter - arc.FirstParameter
    if span > math.pi / 2.0 + 0.2:
        raise RuntimeError("groove fillet arc took the long way")
    c1 = _v(x + neck_r - bite, y, z_face - s * bite)
    c2 = _v(x + neck_r - bite, y, z_face + s * fillet_r)
    c3 = _v(x + neck_r + fillet_r, y, z_face - s * bite)
    wire = Part.Wire([
        Part.makeLine(c1, c2),
        Part.makeLine(c2, a),
        arc,
        Part.makeLine(b, c3),
        Part.makeLine(c3, c1),
    ])
    face = Part.Face(wire)
    return face.revolve(_v(x, y, z_face), _v(0, 0, 1), 360)


def _arm_spool(lay):
    """Same stack as the base peg. Foot, one round, neck, cone, one cylinder.

    The cone meets the cylinder on the same radius, so the join is not a
    ledge. That cylinder is the fence and it runs up into the holder. There
    is no second fillet, no smaller stem, and no skirt. The sole is the
    bottom of the foot.
    """
    x = lay["peg_x"]
    y = lay["peg_arm_y"]
    z0 = lay["peg_groove_z0"]
    z1 = lay["peg_groove_z1"]
    neck_r = lay["peg_neck_r"]
    flange_r = lay["peg_flange_r"]
    rise = lay["peg_flange_rise"]
    foot = _cyl_z(x, y, lay["hook_bottom_z"], z0, flange_r)
    # Start inside the foot. Starting below the sole would drop it.
    neck = _cyl_z(x, y, lay["hook_bottom_z"] + 0.25, z1 + 0.45, neck_r)
    cone = Part.makeCone(neck_r, flange_r, rise, _v(x, y, z1), _v(0, 0, 1))
    plug = _cyl_z(x, y, z1 + rise - 0.40, z1 + rise + 0.30, flange_r - 0.25)
    fence = _cyl_z(x, y, z1 + rise, lay["z_pad1"], flange_r)
    foot_fillet = _groove_fillet(x, y, z0, neck_r, 0.80, 1)
    spool = _fuse([foot, neck, cone, plug, fence, foot_fillet])
    # Top outer corner of the sole flange. The sole itself is not touched.
    spool = spool.cut(_flange_rim_cut(x, y, z0, flange_r, 0.45))
    return spool


def _flange_rim_cut(x, y, z_top, radius, tube):
    """Waste to cut off the top outer corner of a flange, leaving a quarter-round.

    The sole, the bottom face, is not touched. tube is the round radius.
    """
    major = radius - tube
    center_z = z_top - tube
    torus = Part.makeTorus(major, tube, _v(x, y, center_z), _v(0, 0, 1))
    outer = _cyl_z(x, y, center_z - 0.02, z_top + 0.08, radius + 0.08)
    inner = _cyl_z(x, y, center_z - 0.20, z_top + 0.30, major - 0.02)
    return outer.cut(inner).cut(torus)


def _root_fillet(x, y, z_plate, radius, fillet_r):
    """Quarter-round where a vertical spool meets the plate.

    Same pocket as the groove fillet. fillet_r must stay under 0.6 mm so the
    round lands on the pad (the pad starts 0.6 mm outside the flange).
    """
    return _groove_fillet(x, y, z_plate, radius, fillet_r, 1)


def _base_spool(lay):
    """Spool rooted in the plate. The upper flange flares at 65 degrees.

    The arm peg uses this same stack. This flare has to clear PrusaSlicer's
    55 degree support threshold (90 is vertical). It meets the vertical
    fence on the same radius, so the join is not a ledge. The fence top
    is flat. A point there only existed to dodge supports, and a flat top
    does not need them.
    """
    x = lay["peg_x"]
    y = lay["peg_base_y"]
    z0 = lay["peg_groove_z0"]
    z1 = lay["peg_groove_z1"]
    neck_r = lay["peg_neck_r"]
    flange_r = lay["peg_flange_r"]
    rise = lay["peg_flange_rise"]
    foot = _cyl_z(x, y, 0.0, z0, flange_r)
    # Overlap the foot and the flare so each fuse has a volume.
    neck = _cyl_z(x, y, 0.25, z1 + 0.45, neck_r)
    cone = Part.makeCone(neck_r, flange_r, rise, _v(x, y, z1), _v(0, 0, 1))
    plug = _cyl_z(x, y, z1 + rise - 0.40, z1 + rise + 0.30, flange_r - 0.25)
    fence = _cyl_z(x, y, z1 + rise, z1 + lay["peg_base_cap"], flange_r)
    foot_fillet = _groove_fillet(x, y, z0, neck_r, 0.80, 1)
    spool = _fuse([foot, neck, cone, plug, fence, foot_fillet])
    # Top outer corner of the lower flange. The sole is not touched.
    spool = spool.cut(_flange_rim_cut(x, y, z0, flange_r, 0.45))
    return spool


def _extend_gap_knuckle(lay):
    """Same gap knuckle, carried further toward the meeting edge.

    The round end stopped flush with the outside of the rubber, so the band
    rolled around that circle. This is the same cylinder on the same axis.
    The pin bore and the post stay where they are. The end is 1.5 mm past
    the x=0.40 nose, so it crosses the meeting edge. There is no lip.
    """
    x1 = lay["base_a0"]
    x0 = -1.10
    if x0 < -2.0:
        raise RuntimeError("hinge cylinder reaches across the gap")
    if x1 - x0 < 0.8:
        raise RuntimeError("hinge cylinder was not extended")
    lay["hinge_end_x"] = x0
    # Overlap the existing knuckle so the fuse is one solid.
    nose = _cyl_x(x0, x1 + 0.08, lay["hy"], lay["hz"], lay["knuckle_r"])
    if (not nose.isValid()) or nose.Volume < 20.0:
        raise RuntimeError("hinge cylinder extension did not form")
    return nose


def _cut_buttress_vertical(shape, x_face, y_edge, z0, z1, radius, y_sign):
    """Quarter-cylinder off one vertical edge of the face that looks at the rubber.

    The axis is inset into the support. The cut does not add plastic toward
    the band, and it stops on this solid so it cannot notch the knuckle.
    """
    r = float(radius)
    cx = x_face - r
    cy = y_edge - y_sign * r
    overhang = 0.06
    y_out = y_edge + y_sign * overhang
    if y_sign > 0.0:
        box = _box(cx - 0.05, cy - 0.05, z0, x_face + overhang, y_out, z1)
    else:
        box = _box(cx - 0.05, y_out, z0, x_face + overhang, cy + 0.05, z1)
    waste = box.cut(_cyl_z(cx, cy, z0 - 0.05, z1 + 0.05, r))
    if waste.isNull() or not waste.Solids:
        raise RuntimeError("hinge buttress edge round made no waste")
    shape = shape.cut(waste)
    if not shape.isValid() or len(shape.Solids) != 1:
        raise RuntimeError("hinge buttress edge round broke the support")
    return shape


def _cut_buttress_top(shape, x0, x1, y_edge, z_edge, radius, y_sign):
    """Quarter-cylinder off one top edge of the sleeper, cut back into the bar.

    Only the exposed run, before the plinth. A cut that continues into the
    plinth or the post would groove those wider solids.
    """
    r = float(radius)
    cy = y_edge - y_sign * r
    cz = z_edge - r
    overhang = 0.06
    y_out = y_edge + y_sign * overhang
    if y_sign > 0.0:
        box = _box(x0, cy - 0.05, cz - 0.05, x1, y_out, z_edge + overhang)
    else:
        box = _box(x0, y_out, cz - 0.05, x1, cy + 0.05, z_edge + overhang)
    waste = box.cut(_cyl_x(x0 - 0.05, x1 + 0.05, cy, cz, r))
    if waste.isNull() or not waste.Solids:
        raise RuntimeError("hinge buttress top round made no waste")
    shape = shape.cut(waste)
    if not shape.isValid() or len(shape.Solids) != 1:
        raise RuntimeError("hinge buttress top round broke the support")
    return shape


def _gap_knuckle_buttress(lay):
    """Web under the gap knuckle so that nose does not snap off.

    The cylinder was hanging past a short post with nothing under it. This
    web stands on the bed, on the gap side of the rubber, and runs up into
    the cylinder. A low sleeper ties the web back to the plinth under the
    band. The strand stays in the open. The edges that face the rubber are
    rounded back into the plastic so the band does not saw on a corner.
    """
    hy = lay["hy"]
    x0 = lay["hinge_end_x"]
    hold = _gap_holder_bounds(lay)
    # The tall web stops before the old tie span, so it is not a wall beside
    # the rubber. The sleeper stays under the band and runs back to the post.
    x_web = 0.00
    y = 2.4
    z_tie = 5.50
    # Buried in the cylinder. The bore is higher, and it starts further in.
    z_web = 12.0
    # Same radius as the post face the band already goes around.
    r = hold["edge_r"]
    if x_web - x0 < 0.8:
        raise RuntimeError("hinge buttress has no length")
    if z_tie > hold["foot_z1"] - 0.40:
        raise RuntimeError("hinge buttress rises into the band")
    if r > y - 0.8 or r > z_tie - 1.2:
        raise RuntimeError("hinge buttress round breaks through the support")
    web = _box(x0, hy - y, 0.0, x_web, hy + y, z_web)
    sleeper = _box(x0, hy - y, 0.0, hold["x_post"] + 0.25, hy + y, z_tie)
    shape = _fuse([web, sleeper])
    # Face toward the rubber. The two vertical edges, from where the sleeper
    # top round meets the side up into the web. Cut on this solid only.
    z_round = z_tie - r
    for y_edge, sign in ((hy + y, 1.0), (hy - y, -1.0)):
        shape = _cut_buttress_vertical(shape, x_web, y_edge, z_round, z_web, r, sign)
    # Exposed top of the sleeper, the two edges a sagging band drapes on.
    # Stop before the plinth. x < 0 is the web, not an outside top edge.
    x_round = lay["base_a0"] - 0.05
    if x_round - x_web < 0.8:
        raise RuntimeError("hinge buttress top round has no length")
    for y_edge, sign in ((hy + y, 1.0), (hy - y, -1.0)):
        shape = _cut_buttress_top(shape, x_web - 0.02, x_round, y_edge, z_tie, r, sign)
    if (not shape.isValid()) or shape.Volume < 80.0:
        raise RuntimeError("hinge buttress did not form")
    lay["hinge_buttress_y"] = y
    lay["hinge_buttress_r"] = r
    return shape


def _pipe_loop(wire, tube):
    origin = wire.Edges[0].valueAt(wire.Edges[0].FirstParameter)
    tangent = wire.Edges[0].tangentAt(wire.Edges[0].FirstParameter)
    circ = Part.Wire([Part.makeCircle(tube, origin, tangent)])
    try:
        return wire.makePipe(Part.Face(circ))
    except Exception:
        return wire.makePipeShell([circ], True, True)


def _minor_arc(p1, p2, p3):
    edge = Part.Arc(_v(*p1), _v(*p2), _v(*p3)).toShape()
    span = edge.LastParameter - edge.FirstParameter
    if span > math.pi + 0.2:
        raise RuntimeError("band arc took the long way around")
    return edge


def _band_on_spools(lay, z_shift):
    """One loop in both grooves. The strands stay on the plastic, beside the necks.

    Equal spool radii: the two strands are the external tangents, and each end
    is a half turn around the neck. Nothing in this path enters the gap.
    """
    z = lay["hook_z"] + z_shift
    tube = lay["hook_band_tube"]
    # Outside the groove-root round, so the tube is not buried in that fillet.
    rc = lay["peg_neck_r"] + tube + lay["peg_band_clear"]
    x = lay["peg_x"]
    ya = lay["peg_arm_y"]
    yb = lay["peg_base_y"]
    edges = [
        Part.makeLine(_v(x + rc, yb, z), _v(x + rc, ya, z)),
        _minor_arc((x + rc, ya, z), (x, ya + rc, z), (x - rc, ya, z)),
        Part.makeLine(_v(x - rc, ya, z), _v(x - rc, yb, z)),
        _minor_arc((x - rc, yb, z), (x, yb - rc, z), (x + rc, yb, z)),
    ]
    return _pipe_loop(Part.Wire(edges), tube)


def _pin_hole_x(x0, x1, y, z, radius, blunt=0.0, up=1.0):
    """Hole along X. The roof points toward up, which is up off the printer bed.

    The base prints back-down, so its roofs point +Z. The arm prints with its
    flat top on the bed, so its roof points -Z and ends up off the bed.
    blunt chops the knife point off the pivot bore. The roof stays steep.
    Leave blunt at 0 for the switch screws.
    """
    sign = 1.0 if float(up) >= 0.0 else -1.0
    hole = _cyl_x(x0 - 0.4, x1 + 0.4, y, z, radius)
    peak = radius * 1.55
    half = min(float(blunt) * 0.5, radius * 0.42)

    def rz(offset):
        return z + sign * offset

    if half < 0.15:
        pts = [
            _v(x0 - 0.4, y - radius, z),
            _v(x0 - 0.4, y + radius, z),
            _v(x0 - 0.4, y, rz(radius + peak)),
            _v(x0 - 0.4, y - radius, z),
        ]
    else:
        z_flat = rz((radius + peak) * (1.0 - half / radius))
        pts = [
            _v(x0 - 0.4, y - radius, z),
            _v(x0 - 0.4, y + radius, z),
            _v(x0 - 0.4, y + half, z_flat),
            _v(x0 - 0.4, y - half, z_flat),
            _v(x0 - 0.4, y - radius, z),
        ]
    if sign < 0.0:
        pts.reverse()
    roof = Part.Face(Part.makePolygon(pts)).extrude(_v((x1 - x0) + 0.8, 0, 0))
    return hole.fuse(roof)


# M3 heat-set insert from the AliExpress M2-M8 kit. Use the one that is
# 4.2 mm across and 4 mm long. These bosses are 8 mm across, so a 5 mm
# insert does not fit. The hole is 4.0 mm in CAD. Printed PETG comes out
# a little small, which is the bite for that knurl.
INSERT_OD_R = 2.10
INSERT_LEN_MM = 4.0
INSERT_HOLE_R = 2.00
# From the boss top. The 4 mm brass sits on the floor of this hole, so its
# top is 1.2 mm below the boss. The M3x6 then pulls that far before the
# threads are home. The floor stays inside the boss, above the back face.
INSERT_RELAY_DEPTH = 5.2
# From the boss top. 7.0 mm reached z=-0.2 once the tower dropped 1 mm
# and opened the back of the plate. 6.0 mm leaves the floor at z=0.8.
INSERT_ESP_DEPTH = 6.0
INSERT_SWITCH_DEPTH = 6.2
# ISO 7380 M3 button head from the screw kit: 5.7 mm across, 1.65 mm tall.
# The clamp has no insert. The head sits in a seat of that shape and clamps
# the bar. The shank is a clearance hole into the insert in the boss.
BUTTON_HEAD_R = 2.85
BUTTON_HEAD_H = 1.65
CLAMP_SEAT_R = 3.15
CLAMP_SEAT_DEPTH = 1.80
CLAMP_SHANK_R = 1.70
# Tall enough for the head pocket and a floor under it. The M3x8 and M3x6
# still land inside the boss inserts. The neck is widened in the plate plane.
CLAMP_THICK_MM = 4.4
CLAMP_EAR_R = 4.80
# Plan rounds. The collar meets the bar through a fillet, and the bar corners
# are rounded, so the outline has no sharp corner in the plate.
CLAMP_CORNER_R = 1.6
CLAMP_RELAY_HALF = 9.0
CLAMP_RELAY_FILLET = 3.2
CLAMP_ESP_FILLET = 1.8
# The tower used to stop level with the board. The screw then bottomed on
# the tower and the bar could not press the PCB. This drop is the travel.
CLAMP_BOSS_DROP = 1.0
# Flat plate on the stile. Three times the 0.9 mm skin. The hinge, the
# pin, and the boards stay on the 3.6 mm deck so the band still returns the arm.
PLATE_SKIN_MM = 2.7
# Gentler than 22 mm. A 0.71 mm strip binds on the tighter bend.
FEELER_R = 36.0
# The switch body, holes, and lever move down the door together.
# 1.2 mm leaves the mounting block clear of the arm's upper ear.
SWITCH_DROP_MM = 1.2
# End play between two vertical PETG faces. 0.10 mm welds on a Core One.
# 0.15 mm is the smallest gap that still moves. This is not the 0.3 mm
# Prusa starts with for two loose printed parts.
CHEEK_AXIAL = 0.15
# Land of each cheek along the pin. Long enough for a 2.10 mm teardrop.
CHEEK_LAND = 3.2
# D1 mini headers are added on the long edges. Keep plastic off those rows.
# The USB end of each row is bare, and that is where the clamp bites.
ESP_PIN_CLEAR = 3.2
ESP_USB_BARE = 7.2
# Plan gap so the board drops in between vertical stops. 0.10 mm welds.
ESP_DROP_CLEAR = 0.35
# How far a stop rises past the board top. No lip folds back over the board.
ESP_WALL_ABOVE = 1.4
ESP_STANDOFF = 2.6
# Bulky power plug in front of the D1 mini. The bay sits below the base
# spool, so it can run toward the gap without meeting the peg or the bands.
# It is taller above the jack than below it: the screw boss is on the lower corner.
ESP_PORT_CLEAR_MM = 5.0
ESP_PORT_X0 = 1.2
ESP_BAY_ABOVE = 11.0
ESP_BAY_BELOW = 5.2
# The relay can's pins hang through the board. The pad used to meet the PCB.
RELAY_LEAD_CLEAR = 4.0


def _insert_hole_z(x, y, z_mouth, depth, radius):
    """Blind hole opening upward, with a short lead-in for the insert."""
    hole = _cyl_z(x, y, z_mouth - depth, z_mouth + 0.15, radius)
    lead = Part.makeCone(
        radius, radius + 0.40, 0.50,
        _v(x, y, z_mouth - 0.40), _v(0, 0, 1),
    )
    return hole.fuse(lead)


def _button_seat(x, y, z0, z1):
    """Clearance for the shank, and a flat pocket the button head sits in."""
    shank = _cyl_z(x, y, z0 - 0.25, z1 + 0.2, CLAMP_SHANK_R)
    seat = _cyl_z(x, y, z1 - CLAMP_SEAT_DEPTH, z1 + 0.2, CLAMP_SEAT_R)
    return shank.fuse(seat)


def layout(p):
    """Numbers that follow from the spreadsheet.

    The pin runs along X. The arm rocks in the YZ plane, up and down.
    """
    warnings = []
    stile_w = p["stile_width_mm"]
    margin = p["side_margin_mm"]
    gap = p["meeting_gap_mm"]
    # The pin is on the peg line, not hinge_x_mm. That cell stays on the sheet.
    hy = p["hinge_y_mm"]
    swing = abs(p["swing_deg"])
    # Positive about +X lifts the end that hangs in the gap.
    spin = swing
    slide = 0.0
    travel = p["switch_travel_mm"]
    half = travel / 2.0
    sx = max(-half, min(half, p["switch_slide_x_mm"]))
    sy = max(-half, min(half, p["switch_slide_y_mm"]))
    if abs(sx - p["switch_slide_x_mm"]) > 0.05 or abs(sy - p["switch_slide_y_mm"]) > 0.05:
        warnings.append(
            "Switch slide is outside the %.0f mm window. The sheet value was clamped." % travel
        )

    pz = p["plate_thickness_mm"]
    # The pin stays on this deck. Dropping it lets the arm spool swing past
    # the axis, and the band then holds the feeler up. The flat plate is
    # PLATE_SKIN_MM and does not move the pin.
    if pz < 3.4:
        warnings.append(
            "Plate deck is %.2f mm. The pin follows it and will sit too low." % pz
        )
    knuckle_r = 3.10
    arm_r = 3.10
    hz = pz + 10.2

    tongue_x1 = -0.9
    tongue_x0 = tongue_x1 - p["tongue_reach_mm"]
    if tongue_x0 < -gap + 0.4:
        warnings.append("The tongue reach is wider than the gap. Shorten tongue_reach_mm.")

    bite = 0.50
    leg_x1 = tongue_x1 - bite + slide
    leg_x0 = leg_x1 - p["ruler_thick_mm"]

    # Cleat the strip slots into. No screws through the metal.
    # The cleat sits high enough that a full rock cannot dig the down side into the plate.
    # If it could, the feeler would jam up and keep reporting locked after the tongue dropped.
    pad_y0, pad_y1 = hy - 12.2, hy + 12.2
    # High enough that a stack of bands fits under the holder, and the ear still
    # overlaps the knuckle. The lug stays low so the switch press does not change.
    # The floor of the holder sits 0.35 mm above the knuckle.
    z_slot = hz + knuckle_r + 0.35 + 1.4
    z_pad0 = z_slot - 1.4
    z_pad1 = z_slot + 3.6

    # The pegs stay on the gap side. The barrel crosses that same line and
    # keeps going toward the glass, so the pull is between the cheeks instead
    # of hung off the end. 1.5 mm of barrel past the peg still keeps the line
    # inside after the 0.15 mm cheek gap. The old 2.0 mm land left the gap
    # post under 1 mm thick, which is too little to hold the cheek.
    peg_x = 6.5
    arm_x0 = peg_x - 1.5
    arm_x1 = peg_x + 15.5
    base_a1 = arm_x0 - CHEEK_AXIAL
    base_a0 = base_a1 - CHEEK_LAND
    base_b0 = arm_x1 + CHEEK_AXIAL
    base_b1 = base_b0 + CHEEK_LAND
    if not (base_a1 < peg_x < base_b0):
        warnings.append("Rubber band is outside the cheeks, so it will rack the arm.")
    # Holder stays where the strip feeds. It is no longer stopped by a cheek
    # beside it. The pin is underneath.
    pad_x0 = 1.6
    pad_x1 = 11.85
    plinth_z1 = pz + 1.8

    # The old lug box. The finger crown replaces it as the contact. Kept so a
    # missing crown still has a box, and so lug_top still means "how high the
    # moving arm reaches."
    lug_x0, lug_x1 = arm_x0 + 1.2, arm_x1 + 11.0
    lug_y0, lug_y1 = hy + 7.2, hy + 13.2
    lug_z0, lug_z1 = pz + 3.6, pz + 5.8

    tip_y, tip_z = _rot_x(hy, -p["ruler_into_gap_mm"], hy, hz, spin)
    rise = tip_y - hy
    if rise < 3.0:
        warnings.append("The feeler only rises %.1f mm. Increase swing_deg." % rise)
    if tip_z > -1.0:
        warnings.append("At full rock the bent end climbs out of the gap.")

    # The switch stands above the pivot, on the glass side of it. The lever
    # hangs down to a short post on the barrel. The post swings outward and
    # pushes the lever into the body. Contact is about 12 mm down the lever.
    # The post stays above the hinge cheeks and above the haunch.
    cam_nose_r = 1.70
    cam_nose_y = hy + 10.2
    cam_nose_z = hz + 1.6
    # This rock carries the post about 3.3 mm outward. The gap leaves the
    # press inside the lever and off the switch body.
    # Was 2.60. At a full rock the crown had already passed most of the
    # blade and only a corner still touched, so the click was easy to miss.
    # Further out, that same rock sits in the blade. Closer, and the crown
    # misses it. Rest clearance stays open.
    rest_gap = 3.00
    nose_outer_z = cam_nose_z + cam_nose_r
    # The real lever is straight but it leaves the hinge toward the door,
    # not parallel to the plate. 10 degrees clears the hinge cheek and the
    # axle horn, and the tip stays above the plate. The body sits out at
    # the hinge; the contact stays on the finger.
    lever_ang = math.radians(10.0)
    s_hit = 12.0
    # Down the door. The sheet slide is still added on top of this.
    contact_y = cam_nose_y + sy - SWITCH_DROP_MM
    contact_z = nose_outer_z + rest_gap + sx + 0.50
    hinge_y = contact_y + s_hit * math.cos(lever_ang)
    hinge_z = contact_z + s_hit * math.sin(lever_ang)
    # Positive sx opens the gap. Positive sy lifts the whole switch.
    body_y0 = hinge_y - 2.2
    body_y1 = body_y0 + 27.8
    lever_y0 = contact_y - 1.2
    lever_y1 = body_y0 + 0.6
    sy_min = -half
    sy_max = half

    # V-153. Thickness 10.3 along X, height 15.9 out from the door, length 27.8 up.
    # Hinge at the bottom. Lever hangs below the body. Holes through X, 22.2 apart.
    # The block is 8 mm on the gap side. A heat-set insert sits in each hole,
    # on the switch side. The gap face stays closed. The block starts above
    # the cheeks and clear of the spool, so it does not meet the pivot.
    # Past the glass cheek. A blade over the cheek would cut through it on the way down.
    lever_x0 = base_b1 + 0.45
    lever_x1 = lever_x0 + 5.0
    # The blade occupies the glass side of the body, 0.95 mm short of that face.
    body_x0 = lever_x0 - 4.35
    body_x1 = body_x0 + 10.3
    cam_nose_x = (lever_x0 + lever_x1) / 2.0
    body_z0 = hinge_z - 0.4
    body_z1 = body_z0 + 15.9
    lever_z0 = contact_z - 0.50
    lever_z1 = contact_z + 0.50
    pitch = 22.2
    # Omron V mounting figure: the two holes are opposite corners of a
    # 22.2 by 10.3 mm pattern, 2.8 mm off the ends and off opposite edges.
    # Low hole is by the lever hinge, toward the outside. High hole is by
    # the terminals, toward the door. The other diagonal let the screws
    # miss the physical switch.
    hole_ya = body_y0 + 2.8
    hole_yb = body_y1 - 2.8
    hole_z_out = body_z1 - 2.8
    hole_z_door = body_z0 + 2.8
    hole_z = (body_z0 + body_z1) / 2.0
    wall_x0 = body_x0 - 8.0
    wall_x1 = body_x0
    wall_y0 = body_y0 - 1.6
    wall_y1 = body_y1 + 1.6
    wall_z0 = 0.0
    # Upper hole roof is a blunt teardrop about 4.2 mm above the center.
    # The wall covers that higher hole, whichever end of the body it is on.
    wall_z1 = hole_z_out + 5.0
    lug_top = cam_nose_y + cam_nose_r

    # Two spools. The band sits in the necks, on the plastic, clear of the
    # strip edge (the leg is near x=-2). The seat is below the pin. A second
    # band sits in the same groove, not up on the cap. peg_x is set with the
    # barrel: the pin is on this line.
    peg_neck_r = 3.05
    peg_flange_r = 5.5
    # Cap reaches back into the holder (holder ends at y = pad_y1).
    peg_arm_y = (pad_y1 - 0.40) + peg_flange_r
    peg_base_y = peg_arm_y - 54.0
    # Arm sole. Daylight above the plate (3.6).
    hook_bottom_z = 4.8
    # Seat 8.30 mm. The arm sole stays at 4.8, so the lower flange is 1.8 mm
    # instead of 1.1 mm. A seat near 8.8 makes a second band in this groove
    # pull the feeler up. Do not go there.
    hook_z = 8.30
    # Foot is the lower flange. On the arm it is the sole, up to the groove.
    peg_groove = 1.70
    peg_groove_z0 = hook_z - peg_groove
    peg_groove_z1 = hook_z + peg_groove
    hook_band_tube = 0.50
    # The groove round ends near neck + 0.80. The tube sits just outside that
    # round. Both strands run between the cheeks, under the barrel.
    peg_band_clear = 0.80
    # A second band, higher in the same groove. Still below the cap.
    hook_stack = 0.85
    band_top = hook_z + hook_stack + hook_band_tube
    if hz - knuckle_r < band_top + 0.35:
        warnings.append(
            "Knuckle bottom meets the rubber (clearance %.2f mm)."
            % ((hz - knuckle_r) - band_top)
        )
    # Base upper flange. PrusaSlicer supports a slope shallower than 55
    # degrees from horizontal (90 is vertical). 65 degrees clears that.
    # The fence above the flare is vertical, so a band cannot walk off.
    peg_flange_rise = (peg_flange_r - peg_neck_r) * math.tan(math.radians(65.0))
    peg_fence = 2.2
    peg_base_cap = peg_flange_rise + peg_fence
    # D1 mini. The antenna end still crosses the metal. The USB end is dropped
    # below the base spool so a long power plug clears the peg.
    esp_l = p["esp_length_mm"]
    esp_w = p["esp_width_mm"]
    esp_x1 = stile_w + 8.0
    esp_x0 = esp_x1 - esp_l
    peg_bottom = peg_base_y - peg_flange_r
    usb_y = peg_bottom - ESP_PORT_CLEAR_MM - ESP_BAY_ABOVE
    esp_y1 = usb_y + esp_w / 2.0
    esp_y0 = esp_y1 - esp_w

    plate_x0 = margin
    plate_x1 = stile_w - margin
    # Keep the plate under the lower spool, including its flange.
    plate_y0 = min(esp_y0, peg_base_y - peg_flange_r - 8.0) - 4.0
    plate_y1 = wall_y1 + 3.5

    # Gap knuckle is closed. Glass end is a pocket with a wedged mouth.
    # The tip used to stop 0.90 mm past the inner cheek (wall 2.3 mm) and
    # walked back out. 1.30 mm of end wall leaves the walk-out sample at
    # base_a0 + 1.1 solid and seats about 1.9 mm of a 1.75 mm filament.
    # The pin-hole helper pads 0.4 mm past this face, so the bore call
    # passes axle_x0 + 0.4 and the blind end lands here.
    axle_wall = 1.30
    axle_x0 = base_a0 + axle_wall
    axle_pocket_x = base_b1 + 6.0

    # Relay bay below the spool and the D1 mini. The long side crosses the face.
    # Beside the ESP there is no room: the band owns the gap side, the antenna
    # already hangs off the glass. The stile runs down the door, so the bay does too.
    relay_l = p["relay_length_mm"]
    relay_w = p["relay_width_mm"]
    if relay_l > stile_w - 0.3:
        warnings.append(
            "Relay board is %.1f mm and the stile face is %.1f mm. It hangs past the metal."
            % (relay_l, stile_w)
        )
    relay_x0 = max(0.20, (stile_w - relay_l) / 2.0)
    relay_x1 = relay_x0 + relay_l
    esp_floor_y0 = esp_y0 - 1.2
    spool_pad_y0 = peg_base_y - peg_flange_r - 1.2
    relay_y1 = min(esp_floor_y0, spool_pad_y0) - 3.2
    relay_y0 = relay_y1 - relay_w
    # Left half of the lower edge, 20 mm in from the gap. The old bar sat
    # 20 mm in from the glass end. The bar only covers the first few
    # millimetres of that edge, so it misses the high/low jumper.
    relay_clamp_x = relay_x0 + (relay_l - 30.0)
    relay_clamp_y = relay_y0 - 4.0
    # Posts, not a full pad. The leads under the can need this air.
    relay_pcb_z0 = pz + RELAY_LEAD_CLEAR
    relay_pcb_z1 = relay_pcb_z0 + 1.6
    # Bar underside is the board top. The tower stops short of that, so the
    # screw loads the board instead of bottoming on the boss.
    relay_seat_z = relay_pcb_z1
    relay_boss_z = relay_seat_z - CLAMP_BOSS_DROP
    relay_lip_z0 = relay_pcb_z1 + 0.30
    relay_lip_z1 = relay_lip_z0 + 1.35
    # D1 mini sits on a center shelf. USB at the gap end, antenna past the stile.
    esp_pcb_z0 = pz + ESP_STANDOFF
    esp_pcb_z1 = esp_pcb_z0 + 1.6
    # Collar at the lower USB corner, clear of the cable bay and the relay lip.
    clamp_x = esp_x0 - 7.0
    clamp_y = esp_y0 + 1.8
    # Wide bay in front of the lips. The lower edge stops above the boss.
    port_y0 = usb_y - ESP_BAY_BELOW
    port_y1 = usb_y + ESP_BAY_ABOVE
    if port_y0 < clamp_y + CLAMP_EAR_R + 0.4:
        warnings.append("ESP plug bay runs into the screw boss.")
    # Tongue bears on the board top. The tower is CLAMP_BOSS_DROP below it.
    clamp_seat_z = esp_pcb_z1

    lay = {
        "warnings": warnings,
        "plate_x0": plate_x0,
        "plate_x1": plate_x1,
        "stile_w": stile_w,
        "plate_y0": plate_y0,
        "plate_y1": plate_y1,
        "axle_wall": axle_wall,
        "axle_x0": axle_x0,
        "axle_pocket_x": axle_pocket_x,
        "relay_x0": relay_x0,
        "relay_x1": relay_x1,
        "relay_y0": relay_y0,
        "relay_y1": relay_y1,
        "relay_clamp_x": relay_clamp_x,
        "relay_clamp_y": relay_clamp_y,
        "relay_pcb_z0": relay_pcb_z0,
        "relay_pcb_z1": relay_pcb_z1,
        "relay_seat_z": relay_seat_z,
        "relay_boss_z": relay_boss_z,
        "relay_lip_z0": relay_lip_z0,
        "relay_lip_z1": relay_lip_z1,
        "pz": pz,
        "plate_skin": PLATE_SKIN_MM,
        "gap": gap,
        "hx": peg_x,
        "hy": hy,
        "hz": hz,
        "filament_r": p["filament_mm"] / 2.0,
        # Smooth 1.75 mm pin in a teardrop, not two printed shafts. 0.35 mm
        # diametral is the Core One floor in PETG: the hole prints a little
        # small and still lets the pin start. Both bores match so the pin
        # cannot tilt in the cheeks more than it tilts in the arm.
        "bore_r": 1.05,
        "arm_bore_r": 1.05,
        "spin": spin,
        "swing": swing,
        "slide": slide,
        "sx": sx,
        "sy": sy,
        "half": half,
        "sy_min": sy_min,
        "sy_max": sy_max,
        "sx_min": -half,
        "sx_max": half,
        "tongue_x0": tongue_x0,
        "tongue_x1": tongue_x1,
        "leg_x0": leg_x0,
        "leg_x1": leg_x1,
        "z_pad0": z_pad0,
        "z_pad1": z_pad1,
        "z_slot": z_slot,
        "plinth_z1": plinth_z1,
        "pad_x0": pad_x0,
        "pad_x1": pad_x1,
        "pad_y0": pad_y0,
        "pad_y1": pad_y1,
        "arm_x0": arm_x0,
        "arm_x1": arm_x1,
        "base_a0": base_a0,
        "base_a1": base_a1,
        "base_b0": base_b0,
        "base_b1": base_b1,
        "knuckle_r": knuckle_r,
        "arm_r": arm_r,
        "lug_x0": lug_x0,
        "lug_x1": lug_x1,
        "lug_y0": lug_y0,
        "lug_y1": lug_y1,
        "lug_z0": lug_z0,
        "lug_z1": lug_z1,
        "lug_top": lug_top,
        "cam_nose_x": cam_nose_x,
        "cam_nose_y": cam_nose_y,
        "cam_nose_z": cam_nose_z,
        "cam_nose_r": cam_nose_r,
        "rest_gap": rest_gap,
        "tip_rise": rise,
        "tip_swing_z": tip_z,
        "lever_x0": lever_x0,
        "lever_x1": lever_x1,
        "lever_y0": lever_y0,
        "lever_y1": lever_y1,
        "lever_z0": lever_z0,
        "lever_z1": lever_z1,
        "lever_ang": lever_ang,
        "lever_hinge_y": hinge_y,
        "lever_hinge_z": hinge_z,
        "lever_len": 59.4,
        "body_x0": body_x0,
        "body_x1": body_x1,
        "body_y0": body_y0,
        "body_y1": body_y1,
        "body_z0": body_z0,
        "body_z1": body_z1,
        "hole_ys": (hole_ya, hole_yb),
        "hole_zs": (hole_z_out, hole_z_door),
        "hole_z": hole_z,
        "pitch": pitch,
        "wall_x0": wall_x0,
        "wall_x1": wall_x1,
        "wall_y0": wall_y0,
        "wall_y1": wall_y1,
        "wall_z0": wall_z0,
        "wall_z1": wall_z1,
        "esp_x0": esp_x0,
        "esp_x1": esp_x1,
        "esp_y0": esp_y0,
        "esp_y1": esp_y1,
        "port_x0": ESP_PORT_X0,
        "port_y0": port_y0,
        "port_y1": port_y1,
        "esp_pcb_z0": esp_pcb_z0,
        "esp_pcb_z1": esp_pcb_z1,
        "clamp_x": clamp_x,
        "clamp_y": clamp_y,
        "clamp_seat_z": clamp_seat_z,
        "peg_x": peg_x,
        "peg_neck_r": peg_neck_r,
        "peg_flange_r": peg_flange_r,
        "peg_arm_y": peg_arm_y,
        "peg_base_y": peg_base_y,
        "peg_groove_z0": peg_groove_z0,
        "peg_groove_z1": peg_groove_z1,
        "hook_x0": peg_x - peg_flange_r,
        "hook_x1": peg_x + peg_flange_r,
        "hook_arm_y": peg_arm_y,
        "hook_base_y": peg_base_y,
        "band_arm_y": peg_arm_y,
        "band_base_y": peg_base_y,
        "hook_z": hook_z,
        "hook_bottom_z": hook_bottom_z,
        "hook_band_tube": hook_band_tube,
        "peg_band_clear": peg_band_clear,
        "hook_stack": hook_stack,
        "peg_base_cap": peg_base_cap,
        "peg_flange_rise": peg_flange_rise,
        "depth": p["stile_depth_mm"],
        "half_w": p["ruler_width_mm"] / 2.0,
    }
    return lay


def _screw(x, y, z_bearing, under_head):
    """M3 button head. z_bearing is the flat underside. under_head is the shank."""
    head = _cyl_z(x, y, z_bearing, z_bearing + BUTTON_HEAD_H, BUTTON_HEAD_R)
    shank = _cyl_z(x, y, z_bearing - under_head, z_bearing + 0.05, 1.5)
    socket = _cyl_z(
        x, y,
        z_bearing + BUTTON_HEAD_H - 1.05,
        z_bearing + BUTTON_HEAD_H + 0.15,
        1.0,
    )
    return head.cut(socket).fuse(shank)


def _nut(x, y, z0):
    return _hex(x, y, z0, z0 + 2.4, 5.5)


# M3x16 is 16 mm under the head. The head in the reference is 3 mm, so the
# tip is 19 mm from the outer face. That reaches through the switch body
# and the 4 mm insert, and it stops inside the block.
SWITCH_SCREW_UNDER_HEAD_MM = 16.0
SWITCH_SCREW_HEAD_MM = 3.0
SWITCH_SHANK_R_MM = 1.5


def _switch_screw_overall():
    return SWITCH_SCREW_UNDER_HEAD_MM + SWITCH_SCREW_HEAD_MM


def _screw_x(x_head, y, z, length=12.0):
    """Socket head at x_head, shank running toward -X.

    length is measured from the outer head face, so it includes the head.
    """
    head_h = 3.0
    head = _cyl_x(x_head - head_h, x_head, y, z, 2.8)
    shank = _cyl_x(x_head - length, x_head - head_h + 0.2, y, z, 1.5)
    socket = _cyl_x(x_head - head_h - 0.1, x_head + 0.2, y, z, 1.15)
    return head.cut(socket).fuse(shank)


def _hex_x(x0, x1, y, z, across_flats):
    radius = across_flats / math.sqrt(3.0)
    pts = []
    for i in range(6):
        ang = math.radians(60 * i + 30)
        pts.append(_v(x0, y + radius * math.cos(ang), z + radius * math.sin(ang)))
    pts.append(pts[0])
    face = Part.Face(Part.makePolygon(pts))
    return face.extrude(_v(x1 - x0, 0, 0))


def _switch_wall(lay):
    """Solid block the switch bolts to. Two round holes, no slot and no plate."""
    return _rounded_prism(
        lay["wall_x0"], lay["wall_y0"],
        lay["wall_x1"], lay["wall_y1"],
        2.0,
        lay["wall_z0"], lay["wall_z1"],
    )


def _relay_bay(p, lay):
    """Corner posts and one lip. The clamp is a separate print.

    The listing gives four 3.1 mm holes and does not give their spacing, so
    those holes are not used. The board sits on the posts. The metal leads
    under the relay can hang in the air between them. Screw terminals stay
    at the glass end. The input pins stay open at the gap end.
    """
    x0, x1 = lay["relay_x0"], lay["relay_x1"]
    y0, y1 = lay["relay_y0"], lay["relay_y1"]
    stile_w = p["stile_width_mm"]
    skin = lay["plate_skin"]
    pad = _rounded_prism(
        max(0.40, x0 - 0.3),
        lay["relay_clamp_y"] - 5.2,
        min(stile_w - 0.20, x1 + 0.3),
        y1 + 0.6,
        2.2,
        0.0,
        skin,
    )
    parts = [pad]
    # Corners only. The can, and the pins under it, sit in the open middle.
    # Posts start on the bed so they meet the thin plate.
    pw, ph = 5.2, 4.6
    z_post = lay["relay_pcb_z0"]
    for xa, xb in ((x0 + 0.5, x0 + 0.5 + pw), (x1 - 0.5 - pw, x1 - 0.5)):
        for ya, yb in ((y0 + 0.5, y0 + 0.5 + ph), (y1 - 0.5 - ph, y1 - 0.5)):
            parts.append(_box(xa, ya, 0.0, xb, yb, z_post))
    # Hook on the upper edge. The board slides in from the glass end.
    lip_x0 = x0 + 4.0
    lip_x1 = min(x1 - 12.0, stile_w - 1.2)
    parts.append(_box(lip_x0, y1 + 0.20, 0.0, lip_x1, y1 + 1.5, lay["relay_lip_z1"]))
    parts.append(_box(lip_x0, y1 - 1.5, lay["relay_lip_z0"], lip_x1, y1 + 0.4, lay["relay_lip_z1"]))
    parts.append(_cyl_z(
        lay["relay_clamp_x"], lay["relay_clamp_y"],
        0.0, lay["relay_boss_z"], 4.0,
    ))
    return parts


def _esp_port_cut(lay):
    """Long open bay in front of the micro-USB port. Floor stays, top stays open.

    The wide part stops before the USB lips and above the screw boss.
    A short throat reaches the jack between those lips.
    """
    x0 = lay["esp_x0"]
    usb_y = (lay["esp_y0"] + lay["esp_y1"]) / 2.0
    # Floor stays 0.50 mm above the back face so the bay does not punch
    # through. The plate around the bay is the full skin.
    throat = _box(x0 - 2.0, usb_y - 6.8, 0.50, x0 + 1.4, usb_y + 6.8, 28.0)
    bay = _box(lay["port_x0"], lay["port_y0"], 0.50, x0 - 1.7, lay["port_y1"], 28.0)
    return _fuse([throat, bay])


def _esp_cable(lay):
    """Stand-in for a bulky power plug. The cable leaves out the front."""
    x0 = lay["esp_x0"]
    usb_y = (lay["esp_y0"] + lay["esp_y1"]) / 2.0
    z_b = lay["esp_pcb_z0"]
    # Wide body in the bay, then a narrower nose through the throat to the jack.
    wide = _box(
        lay["port_x0"] + 1.0, lay["port_y0"] + 0.8, 1.40,
        x0 - 2.0, lay["port_y1"] - 0.8, z_b + 9.0,
    )
    nose = _box(x0 - 1.9, usb_y - 6.2, 1.40, x0 + 0.4, usb_y + 6.2, z_b + 9.0)
    stub = _box(x0 - 16.0, usb_y - 2.4, z_b + 3.0, x0 - 7.0, usb_y + 2.4, 24.0)
    return _fuse([wide, nose, stub])


def _esp_header_rows(lay):
    """Header plastic and pins on both long edges, above the board."""
    x0 = lay["esp_x0"] + ESP_USB_BARE
    x1 = lay["esp_x1"] - 5.6
    z0 = lay["esp_pcb_z1"]
    z1 = z0 + 8.6
    y0, y1 = lay["esp_y0"], lay["esp_y1"]
    lower = _box(x0, y0 - 0.3, z0 + 0.15, x1, y0 + 2.6, z1)
    upper = _box(x0, y1 - 2.6, z0 + 0.15, x1, y1 + 0.3, z1)
    return lower, upper


def _esp_pin_keepouts(lay):
    """Air the headers and a dupont plug need. Taller than the header body."""
    x0 = lay["esp_x0"] + ESP_USB_BARE
    x1 = lay["esp_x1"] - 5.6
    z0 = lay["esp_pcb_z1"] + 0.12
    # Past the header body, so a plug can seat. The glass-end bridge is above this.
    z1 = z0 + 11.4
    y0, y1 = lay["esp_y0"], lay["esp_y1"]
    c = ESP_PIN_CLEAR
    lower = _box(x0, y0, z0, x1, y0 + c, z1)
    upper = _box(x0, y1 - c, z0, x1, y1, z1)
    return lower, upper


def _esp_solder_keepouts(lay):
    """Air under each long edge so the header solder does not hit the plate."""
    x0 = lay["esp_x0"] + ESP_USB_BARE
    x1 = min(lay["esp_x1"] - 5.6, lay["stile_w"] - 0.6)
    z0 = lay["pz"] + 0.35
    z1 = lay["esp_pcb_z0"] - 0.25
    y0, y1 = lay["esp_y0"], lay["esp_y1"]
    c = ESP_PIN_CLEAR
    lower = _box(x0, y0 - 0.2, z0, x1, y0 + c, z1)
    upper = _box(x0, y1 - c, z0, x1, y1 + 0.2, z1)
    return lower, upper


def _esp_cradle(p, lay):
    """Shelf and open-top stops. The board drops on from above.

    The USB lips were overhangs, and the board would not pass the gap under
    them. Stops are vertical walls at the blank antenna corners and in the
    pin-free USB zone. Nothing folds over the top of the board, the pin
    rows, or the middle of the antenna.
    """
    x0 = lay["esp_x0"]
    x1 = lay["esp_x1"]
    y0, y1 = lay["esp_y0"], lay["esp_y1"]
    z_board = lay["esp_pcb_z1"]
    z_shelf = lay["esp_pcb_z0"]
    stile = p["stile_width_mm"]
    gap = ESP_DROP_CLEAR
    wall_z1 = z_board + ESP_WALL_ABOVE
    parts = []
    # Center shelf, down to the bed so it meets the thin plate. The pin
    # rows overhang it, so the solder has air.
    shelf_x1 = min(stile - 1.4, x1 - 8.0)
    parts.append(_box(
        x0 + ESP_USB_BARE + 0.8,
        y0 + ESP_PIN_CLEAR + 0.35,
        0.0,
        shelf_x1,
        y1 - ESP_PIN_CLEAR - 0.35,
        z_shelf,
    ))
    # USB end. Vertical fences in the pin-free zone, clear of the jack.
    bare_x1 = x0 + ESP_USB_BARE - 0.6
    parts.append(_box(x0 - 1.6, y0 - 2.2, 0.0, bare_x1, y0 - gap, wall_z1))
    parts.append(_box(x0 - 1.8, y0 - 2.2, 0.0, x0 - gap, y0 + 3.2, wall_z1))
    parts.append(_box(x0 - 1.6, y1 + gap, 0.0, bare_x1, y1 + 2.2, wall_z1))
    parts.append(_box(x0 - 1.8, y1 - 4.6, 0.0, x0 - gap, y1 + 2.2, wall_z1))
    # Antenna end. Headers stop 5.6 mm short of it, and that end is past
    # the stile. A spine under the middle reaches the blank zone. Pads and
    # walls stay on the two corners. The middle of the end stays open.
    x_blank = x1 - 5.6
    parts.append(_box(
        shelf_x1 - 0.4,
        y0 + ESP_PIN_CLEAR + 0.5,
        0.0,
        x_blank + 0.6,
        y1 - ESP_PIN_CLEAR - 0.5,
        z_shelf,
    ))
    parts.append(_box(x_blank + 0.3, y0 + 0.5, 0.0, x1 - 0.6, y1 - 0.5, z_shelf))
    for y_edge, y_sign in ((y0, -1.0), (y1, 1.0)):
        if y_sign < 0:
            wall_ya, wall_yb = y_edge - 2.2, y_edge - gap
            end_ya, end_yb = y_edge - 2.2, y_edge + 4.2
        else:
            wall_ya, wall_yb = y_edge + gap, y_edge + 2.2
            end_ya, end_yb = y_edge - 4.2, y_edge + 2.2
        parts.append(_box(x_blank + 0.3, wall_ya, 0.0, x1 + 1.5, wall_yb, wall_z1))
        parts.append(_box(x1 + gap, end_ya, 0.0, x1 + 1.6, end_yb, wall_z1))
        # The outside wall sits off the board. This pad, only as tall as the
        # shelf, joins that wall to the blank-end slab.
        if y_sign < 0:
            bridge_ya, bridge_yb = y_edge - 0.8, y_edge + 1.2
        else:
            bridge_ya, bridge_yb = y_edge - 1.2, y_edge + 0.8
        parts.append(_box(x_blank + 0.5, bridge_ya, 0.0, x1 - 0.8, bridge_yb, z_shelf))
    # Tower stops below the board. The tongue still bears on the board top.
    boss_top = lay["clamp_seat_z"] - CLAMP_BOSS_DROP
    lay["esp_boss_z"] = boss_top
    lay["lip_z1"] = wall_z1
    parts.append(_cyl_z(lay["clamp_x"], lay["clamp_y"], 0.0, boss_top, 4.0))
    return parts


def _axle_horn(lay):
    """Block past the glass knuckle. Its top is the top of the filament."""
    hy, hz = lay["hy"], lay["hz"]
    return _rounded_prism(
        lay["base_b1"] - 0.60,
        hy - 3.4,
        lay["axle_pocket_x"] + 1.8,
        hy + 3.4,
        1.4,
        0.0,
        hz + lay["filament_r"],
    )


def _filament_ramp_ends(lay):
    """Cheek end of the floor, then the lip. The lip is the high end."""
    hz = lay["hz"]
    fr = lay["filament_r"]
    return (
        lay["base_b1"] - 0.35,
        hz - fr,
        lay["axle_pocket_x"] - 0.30,
        hz + fr - 0.50,
    )


def _filament_ramp_points(lay):
    """Floor polyline. Flat as it leaves the bore, bending up at the lip."""
    x0, z0, x1, z1 = _filament_ramp_ends(lay)
    arc = _arc_between((x0, z0), (x1, z1), 18.0, 14, (0.0, -1.0))
    return [(x, z0 if z < z0 else z) for x, z in arc]


def _filament_wedge(lay):
    """Ramp in the pocket. Low in the bore, bending up at the glass end.

    The side walls and the end wall stay. The floor does not sag in the middle.
    """
    hy, hz = lay["hy"], lay["hz"]
    fr = lay["filament_r"]
    arc = _filament_ramp_points(lay)
    x0 = arc[0][0]
    x1 = arc[-1][0]
    z_top = hz + fr + 2.0
    poly = list(arc) + [(x1, z_top), (x0, z_top)]
    return _extrude_y(hy - 1.15, hy + 1.15, poly)


def _filament_bore_join(lay):
    """Take the horn plug out of the glass bore, above the ramp floor.

    The horn is fused over the cheek hole. This opens that short span so the
    bore feeds the ramp. It does not dig below the floor or widen the cheek.
    """
    hy, hz = lay["hy"], lay["hz"]
    x0 = lay["base_b1"] - 0.70
    x1 = lay["base_b1"] - 0.15
    bore = _cyl_x(x0, x1, hy, hz, lay["bore_r"])
    floor = hz - lay["filament_r"]
    clip = _box(x0 - 0.05, hy - 2.0, floor, x1 + 0.05, hy + 2.0, hz + lay["bore_r"] + 1.2)
    return bore.common(clip)


def _gap_holder_bounds(lay):
    """Flat face the gap strand goes around, and the old tunnel it replaces.

    shelf_z0, foot_z1, and the tie are where the shelf, the foot, and the
    gap wall used to box the rubber in. Those spans stay empty. The face
    is the post. edge_r is cut back into that post, not out toward the band.
    """
    tube = lay["hook_band_tube"]
    rc = lay["peg_neck_r"] + tube + lay["peg_band_clear"]
    y_half = 5.8
    outer = lay["peg_x"] - (rc + tube)
    tie_x0 = 0.05
    tie_x1 = outer - 0.75
    x_post = lay["peg_x"] - (rc - tube) + 0.75
    edge_r = 1.0
    neck = lay["base_a1"] - x_post
    if edge_r > neck - 0.30:
        raise RuntimeError("gap band face round breaks through the post")
    # The gap-face round stops short of the glass face. The square corner
    # left beside the dome is this thick. Round it, do not cross the dome.
    glass_r = neck - edge_r
    if glass_r < 0.30:
        raise RuntimeError("gap band end round breaks through the post")
    return {
        "x0": tie_x0,
        "x1": lay["base_a1"],
        "y": y_half,
        "tie_x0": tie_x0,
        "tie_x1": tie_x1,
        "x_post": x_post,
        "shelf_z0": lay["hook_z"] + lay["hook_stack"] + tube + 0.75,
        "foot_z1": lay["hook_z"] - lay["hook_stack"] - tube - 0.75,
        "z_face": lay["hz"] - lay["knuckle_r"] + 0.40,
        "edge_r": edge_r,
        "glass_r": glass_r,
    }


def _band_face_notch_xz(x_face, z_edge, radius, overhang=0.08):
    """XZ waste outside a quarter-round. Material is +X and below the edge."""
    r = float(radius)
    cx = x_face + r
    cz = z_edge - r
    steps = 10
    pts = [(x_face - overhang, z_edge + overhang), (cx, z_edge + overhang)]
    for i in range(steps + 1):
        a = math.pi / 2.0 + (math.pi / 2.0) * i / float(steps)
        pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    pts.append((x_face - overhang, cz))
    return pts


def _band_face_notch_xy(x_face, y_edge, radius, sign, overhang=0.08):
    """XY waste outside a quarter-round on a vertical end.

    sign is +1 at the +Y end (the post is on the -Y side of that edge).
    """
    r = float(radius)
    cx = x_face + r
    if sign > 0.0:
        cy = y_edge - r
        a0 = math.pi / 2.0
        a1 = math.pi
        y_out = y_edge + overhang
    else:
        cy = y_edge + r
        a0 = -math.pi / 2.0
        a1 = -math.pi
        y_out = y_edge - overhang
    steps = 10
    pts = [(x_face - overhang, y_out), (cx, y_out)]
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / float(steps)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    pts.append((x_face - overhang, cy))
    return pts


def _band_octant(cx, cy, cz, radius, y_sign):
    """Eighth of a ball on the post side of the gap-face corner.

    The stock portion is the +X +Y +Z octant about the center. The post's
    gap face is -X from that center. Spin about Z to land on the right end.
    """
    ball = Part.makeSphere(radius, _v(cx, cy, cz), _v(0, 0, 1), 0, 90, 90)
    turn = 90.0 if y_sign > 0.0 else 180.0
    ball.rotate(_v(cx, cy, cz), _v(0, 0, 1), turn)
    return ball


def _round_band_corner(shape, x_face, y_edge, z_edge, radius, y_sign, overhang=0.08):
    """Replace the sharp corner with a ball.

    Cutting a ball out of the corner leaves the ridge where the two edge
    rounds cross, about 0.22 mm proud of the sphere. Cut the whole corner
    away, then put the octant back. The overlap is a cube around the center,
    inside the ball, reaching into the uncut post. A rectangular slab out to
    the gap face or the end face is the square lip beside the dome.
    """
    r = float(radius)
    cx = x_face + r
    cy = y_edge - y_sign * r
    cz = z_edge - r
    y_out = y_edge + y_sign * overhang
    y0, y1 = (cy, y_out) if cy < y_out else (y_out, cy)
    box = _box(x_face - overhang, y0, cz, cx, y1, z_edge + overhang)
    ball = _band_octant(cx, cy, cz, r, y_sign)
    # 0.22 mm on a side. The far corner is 0.38 mm from the center, inside r.
    bite = 0.22
    overlap = _box(cx - bite, cy - bite, cz - bite, cx + bite, cy + bite, cz + bite)
    kept = _fuse([ball, overlap])
    opened = shape.cut(box)
    if not opened.Solids:
        raise RuntimeError("gap band corner cut broke the base")
    shape = _fuse([opened, kept])
    if not shape.isValid() or len(shape.Solids) != 1:
        raise RuntimeError("gap band corner round broke the base")
    return shape


def _cut_end_top(shape, x0, x1, y_edge, z_edge, radius, sign, overhang=0.08):
    """Cut a quarter-cylinder off the top of an end. Axis runs along X.

    Same center and radius as the dome, so the two meet. The waste box
    steps past the center so the cylinder is not tangent to the box faces.
    """
    r = float(radius)
    cz = z_edge - r
    z_top = z_edge + overhang
    y_out = y_edge + sign * overhang
    if sign > 0.0:
        cy = y_edge - r
        box = _box(x0, cy - 0.05, cz - 0.05, x1, y_out, z_top)
    else:
        cy = y_edge + r
        box = _box(x0, y_out, cz - 0.05, x1, cy + 0.05, z_top)
    waste = box.cut(_cyl_x(x0 - 0.05, x1 + 0.05, cy, cz, r))
    if waste.isNull() or not waste.Solids:
        raise RuntimeError("end top round made no waste")
    shape = shape.cut(waste)
    if not shape.isValid() or len(shape.Solids) != 1:
        raise RuntimeError("end top round broke the base")
    return shape


def _cut_glass_end(shape, x_glass, y_edge, z0, z1, radius, sign, overhang=0.08):
    """Cut a quarter-cylinder off the glass edge of an end. Axis runs along Z.

    The center sits on the dome's glass-side plane, so the round does not
    cross the gap face.
    """
    r = float(radius)
    cx = x_glass - r
    x_out = x_glass + overhang
    if sign > 0.0:
        cy = y_edge - r
        box = _box(cx - 0.05, cy - 0.05, z0, x_out, y_edge + overhang, z1)
    else:
        cy = y_edge + r
        box = _box(cx - 0.05, y_edge - overhang, z0, x_out, cy + 0.05, z1)
    waste = box.cut(_cyl_z(cx, cy, z0 - 0.05, z1 + 0.05, r))
    if waste.isNull() or not waste.Solids:
        raise RuntimeError("glass end round made no waste")
    shape = shape.cut(waste)
    if not shape.isValid() or len(shape.Solids) != 1:
        raise RuntimeError("glass end round broke the base")
    return shape


def _ease_gap_band_face(shape, lay):
    """Flat gap face, edges rounded back into the post.

    The rubber goes around this face. It is not threaded through a window.
    A bulge toward the strand would close the 0.75 mm clearance, so every
    round is a cut. Applied after the hinge fillet: that walk does not
    reach these edges, and a round here cannot fall into the rubber.
    """
    b = _gap_holder_bounds(lay)
    hy = lay["hy"]
    r = b["edge_r"]
    x_face = b["x_post"]
    y0 = hy - b["y"]
    y1 = hy + b["y"]
    z_edge = b["z_face"]
    z0 = lay["plinth_z1"] - 0.20
    # Top edge, the full length of the face, so the round does not stop
    # on a new step. It trims the gap side of the gusset and the knuckle
    # underside. The bore is above this cut.
    shape = shape.cut(_extrude_y(y0 - 0.08, y1 + 0.08, _band_face_notch_xz(x_face, z_edge, r)))
    for y_edge, sign in ((y1, 1.0), (y0, -1.0)):
        shape = shape.cut(_extrude_z(z0, z_edge + 0.08, _band_face_notch_xy(x_face, y_edge, r, sign)))
    # Top of each end before the corner ball is fused back. A later cut
    # across that fuse face leaves the glass side of the neck square.
    # A real cylinder, same center as the dome, so the top does not stair-step.
    glass_r = b["glass_r"]
    x_glass = lay["base_a1"]
    for y_edge, sign in ((y1, 1.0), (y0, -1.0)):
        shape = _cut_end_top(shape, x_face - 0.08, x_glass + 0.08, y_edge, z_edge, r, sign)
    # Glass edge of each end. Tangent to the dome, so it does not cross the
    # gap face. No corner ball and no slab: those came back as blocks.
    # The cut stops on the plinth.
    for y_edge, sign in ((y1, 1.0), (y0, -1.0)):
        shape = _cut_glass_end(
            shape, x_glass, y_edge, lay["plinth_z1"], z_edge + 0.08, glass_r, sign,
        )
    # After the edge rounds. This takes off the ridge where they meet.
    for y_edge, sign in ((y1, 1.0), (y0, -1.0)):
        shape = _round_band_corner(shape, x_face, y_edge, z_edge, r, sign)
    if not shape.isValid() or len(shape.Solids) != 1:
        raise RuntimeError("gap band face round broke the base")
    return shape


def _knuckle_gusset(x0, x1, hy, hz, kr, post_y, z_top):
    """Both crooks where the knuckle meets the post, one solid.

    The roof runs at 60 degrees from horizontal, steep enough for the plate
    on the bed. Each end overlaps the cylinder and the post. The gusset
    stays on the post, inboard of the rubber strands.
    """
    if float(x1 - x0) < 0.4:
        raise RuntimeError("knuckle gusset has no length")
    rise = math.tan(math.radians(60.0))
    y_out = float(post_y)
    z_rel = float(z_top - hz)
    hit = None
    u = 0.0
    while u <= y_out:
        y = y_out - u
        z = z_rel + rise * u
        if y * y + z * z <= kr * kr:
            hit = (y, z)
            break
        u += 0.01
    if hit is None:
        raise RuntimeError("knuckle gusset roof misses the cylinder")
    y_hit, z_hit = hit
    norm = math.hypot(y_hit, z_hit)
    y_bite = y_hit - 0.45 * y_hit / norm
    z_bite = z_hit - 0.45 * z_hit / norm
    z_bot = z_top - 0.30
    y_low = 1.0

    def one(sign):
        pts = [
            (hy + sign * y_low, z_bot),
            (hy + sign * y_out, z_bot),
            (hy + sign * y_out, z_top),
            (hy + sign * y_hit, hz + z_hit),
            (hy + sign * y_bite, hz + z_bite),
        ]
        if sign < 0.0:
            pts.reverse()
        return _extrude_x(x0, x1, pts)

    return _fuse([one(1.0), one(-1.0)])


def _axle_channel(lay):
    """Pocket open toward the viewer. The floor pushes the filament out.

    The gap end is still a closed wall. The glass end keeps its end wall
    and its side walls.
    """
    return _filament_wedge(lay)


def make_base(p, lay):
    r = p["corner_radius_mm"]
    skin = lay["plate_skin"]
    plate = _rounded_prism(
        lay["plate_x0"], lay["plate_y0"], lay["plate_x1"], lay["plate_y1"], r, 0.0, skin
    )
    ear = _rounded_prism(
        lay["plate_x1"] - 0.4,
        lay["esp_y0"] - 2.4,
        p["stile_width_mm"] - 0.4,
        lay["esp_y1"] + 2.4,
        r,
        0.0,
        skin,
    )
    hy, hz = lay["hy"], lay["hz"]
    kr = lay["knuckle_r"]
    # Two knuckles. The pin runs through them, left to right. No fat blend:
    # a blend this close to the band would bury the rubber.
    knuckle_a = _cyl_x(lay["base_a0"], lay["base_a1"], hy, hz, kr)
    knuckle_b = _cyl_x(lay["base_b0"], lay["base_b1"], hy, hz, kr)
    # The plinth stays under the groove. The band crosses above it.
    plinth = _rounded_prism(lay["base_a0"], hy - 8.0, lay["base_b1"], hy + 8.0, 3.2, 0.0, lay["plinth_z1"])
    tube = lay["hook_band_tube"]
    rc = lay["peg_neck_r"] + tube + lay["peg_band_clear"]
    # Gap strand runs just outboard of this face. The post is the flat
    # surface the bands go around. Edges are rounded after the fillet.
    hold = _gap_holder_bounds(lay)
    x_post = hold["x_post"]
    post_a = _box(
        x_post, hy - hold["y"], lay["plinth_z1"] - 0.35,
        lay["base_a1"], hy + hold["y"], hz - kr + 0.40,
    )
    post_b = _box(
        lay["base_b0"], hy - 4.2, lay["plinth_z1"] - 0.35,
        lay["base_b1"], hy + 4.2, hz - kr + 0.40,
    )
    # Side crooks. The cylinder was only kissing the flat top of each post.
    # The gap gusset stays at ±4.2. A roof from the wider post misses the cheek.
    z_post = hz - kr + 0.40
    gusset_a = _knuckle_gusset(x_post, lay["base_a1"], hy, hz, kr, 4.2, z_post)
    gusset_b = _knuckle_gusset(lay["base_b0"], lay["base_b1"], hy, hz, kr, 4.2, z_post)
    # Foot under the barrel, between the strands, so the short gap post is not alone.
    # Vertical corners are rounded so a band beside the block does not see a knife edge.
    glass_inner = lay["peg_x"] + (rc - tube)
    saddle = _rounded_prism(
        x_post, hy - 3.0, glass_inner - 0.80, hy + 3.0, 1.5,
        lay["plinth_z1"] - 0.35, hz - kr - 0.40,
    )
    # Bumper under the arm spar. Stops the feeler drooping. Clear of the band,
    # and below the slab that joins the barrel to the holder.
    rest = _rounded_prism(
        x_post + 0.3, hy + 6.8, lay["arm_x0"] + 2.4, hy + 11.2, 1.3, 0.0,
        hz + kr - 0.85,
    )
    # One block. The finger crosses above it.
    wall = _switch_wall(lay)
    parts = [plate, ear, plinth, post_a, post_b, gusset_a, gusset_b, saddle, knuckle_a, knuckle_b, rest, wall]
    pz = lay["pz"]
    # Shoulder where the plinth rises off the plate. Inset past the rounded ends.
    # +Y stays small: the arm sole sits just above this edge. -Y has room.
    # _cove_x sits inside the solid and adds nothing. This one fills the crook.
    parts.append(_fillet_out_x(lay["base_a0"] + 3.4, lay["base_b1"] - 3.4, hy + 8.0, skin, 0.8, 1, 1))
    parts.append(_fillet_out_x(lay["base_a0"] + 3.4, lay["base_b1"] - 3.4, hy - 8.0, skin, 0.85, -1, 1))

    # Lower spool. Round flanges, a neck for the band, rooted in the plate.
    parts.append(_base_spool(lay))
    # The gap-side flange hangs past the plate (flange near x=1, plate at the
    # margin). That lip is only stuck to the bed. This pad puts plate under it.
    flange_x0 = lay["peg_x"] - lay["peg_flange_r"]
    parts.append(_rounded_prism(
        max(0.40, flange_x0 - 0.60),
        lay["peg_base_y"] - lay["peg_flange_r"] - 1.2,
        lay["plate_x0"] + 0.40,
        lay["peg_base_y"] + lay["peg_flange_r"] + 1.2,
        0.6,
        0.0,
        skin,
    ))
    # Where the spool leaves the plate. Small enough that the round stays on the pad.
    parts.append(_root_fillet(lay["peg_x"], lay["peg_base_y"], skin, lay["peg_flange_r"], 0.50))

    # D1 mini. Headers go on the long edges, so those stay open. The antenna
    # end hangs past the metal and stays clear. The USB port faces the gap.
    parts.extend(_esp_cradle(p, lay))
    parts.extend(_relay_bay(p, lay))

    shape = _fuse(parts)
    shape = _fillet_zone(
        shape,
        1.6,
        (
            lay["base_a0"] - 1.0,
            hy - 9.0,
            lay["pz"] - 0.2,
            lay["base_b1"] + 1.0,
            hy + 9.0,
            hz + kr + 1.0,
        ),
    )
    # After the fillet. The band goes around the flat gap face. The rounds
    # cut back into the post so they do not close on the rubber.
    shape = _ease_gap_band_face(shape, lay)
    # The gap knuckle, longer toward the meeting edge. Same radius. The bore
    # starts further in, so this nose is not drilled and does not fill the seat.
    # The buttress is the support under that nose. It stays out of the strand.
    shape = _fuse([shape, _extend_gap_knuckle(lay)])
    shape = _fuse([shape, _gap_knuckle_buttress(lay)])
    # Gap knuckle stops the filament. Glass end is a pocket.
    # Teardrop roof, point up off the bed, so the bore prints round.
    shape = shape.cut(_pin_hole_x(
        lay["axle_x0"] + 0.4, lay["base_a1"] + 0.2, hy, hz, lay["bore_r"],
    ))
    shape = shape.cut(_pin_hole_x(
        lay["base_b0"] - 0.2, lay["base_b1"] - 0.2, hy, hz, lay["bore_r"],
    ))
    # Heat-set inserts in the bosses. The clamps are clearance holes.
    boss_top = lay["esp_boss_z"]
    shape = shape.cut(_insert_hole_z(
        lay["clamp_x"], lay["clamp_y"], boss_top, INSERT_ESP_DEPTH, INSERT_HOLE_R,
    ))
    rx, ry = lay["relay_clamp_x"], lay["relay_clamp_y"]
    mouth = lay["relay_boss_z"]
    shape = shape.cut(_insert_hole_z(rx, ry, mouth, INSERT_RELAY_DEPTH, INSERT_HOLE_R))

    # Switch inserts, open on the switch side. The roof points up off the bed.
    # The gap face of the block stays closed.
    for yc, zc in zip(lay["hole_ys"], lay["hole_zs"]):
        x1 = lay["wall_x1"]
        x0 = x1 - INSERT_SWITCH_DEPTH
        shape = shape.cut(_pin_hole_x(x0, x1, yc, zc, INSERT_HOLE_R, blunt=0.70))
        shape = shape.cut(Part.makeCone(
            INSERT_HOLE_R + 0.35, INSERT_HOLE_R, 0.45,
            _v(x1 + 0.05, yc, zc), _v(-1, 0, 0),
        ))

    # Horn after the hinge fillet. That walk reads every edge in its box.
    # The pocket walls are this horn: flat on top, only as tall as the filament.
    shape = _fuse([shape, _axle_horn(lay)])
    shape = shape.cut(_axle_channel(lay))
    shape = shape.cut(_filament_bore_join(lay))
    # Pocket for the micro-USB plug. The back face stays closed.
    shape = shape.cut(_esp_port_cut(lay))
    return shape


def _switch_cam(lay):
    """One bar from inside the barrel out to the lever. One height the whole way.

    The outer bar keeps its full section. The extra root stops at the barrel,
    so the cheek is cleared without notching the bar.
    """
    hy, hz = lay["hy"], lay["hz"]
    z_face = lay["cam_nose_z"] + lay["cam_nose_r"]
    y0 = hy + 7.3
    y1 = hy + 13.2
    # Past the spool. The barrel runs under the peg, and this bar must not.
    x0 = max(lay["arm_x0"] + 1.2, lay["peg_x"] + lay["peg_flange_r"] + 0.55)
    x1 = max(lay["cam_nose_x"] + 2.0, lay["lever_x1"] - 0.3)
    z0 = hz - 1.5
    # Full section the whole way out. Extra meat stays inside the barrel,
    # so nothing is notched off the bar to clear the cheek.
    bar = _rounded_prism(x0, y0, x1, y1, 1.3, z0, z_face)
    root = _rounded_prism(x0, hy + 0.5, lay["arm_x1"] - 0.15, y1, 1.3, z0, z_face)
    lay["cam_crown"] = (
        lay["lever_x0"] + 0.15,
        y0 + 1.0,
        z_face - 0.55,
        min(x1, lay["lever_x1"]) - 0.15,
        y1 - 0.5,
        z_face,
    )
    return _fuse([bar, root])


def _cut_round(shape, tool, label):
    """Cut a round out of shape. A failed cut leaves the previous solid."""
    if tool is None or (not tool.isValid()) or tool.Volume < 1e-4:
        print(label, "empty")
        return shape
    try:
        got = shape.cut(tool)
    except Exception as exc:
        print(label, "failed", exc)
        return shape
    if (not got.isValid()) or (not got.Solids):
        print(label, "invalid")
        return shape
    return got


def _convex_round_x(shape, x0, x1, y_face, z_face, radius, y_sign, z_sign):
    """Convex quarter-round on an outside edge that runs along X.

    y_sign and z_sign point out of the solid. The tool is only the sharp
    corner, so the cut does not gouge past the tangent.
    """
    if x1 - x0 < 0.4 or radius < 0.3:
        return shape
    cy = y_face - y_sign * radius
    cz = z_face - z_sign * radius
    disk = _cyl_x(x0, x1, cy, cz, radius)
    pad = 0.06
    if y_sign > 0:
        ya, yb = cy, y_face + pad
    else:
        ya, yb = y_face - pad, cy
    if z_sign > 0:
        za, zb = cz, z_face + pad
    else:
        za, zb = z_face - pad, cz
    return _cut_round(shape, _box(x0, ya, za, x1, yb, zb).cut(disk), "round-x")


def _convex_round_y(shape, y0, y1, x_face, z_face, radius, x_sign, z_sign):
    """Convex quarter-round on an outside edge that runs along Y."""
    if y1 - y0 < 0.4 or radius < 0.3:
        return shape
    cx = x_face - x_sign * radius
    cz = z_face - z_sign * radius
    disk = _cyl_y(y0, y1, cx, cz, radius)
    pad = 0.06
    if x_sign > 0:
        xa, xb = cx, x_face + pad
    else:
        xa, xb = x_face - pad, cx
    if z_sign > 0:
        za, zb = cz, z_face + pad
    else:
        za, zb = z_face - pad, cz
    return _cut_round(shape, _box(xa, y0, za, xb, y1, zb).cut(disk), "round-y")


def _convex_corner(shape, cx, cy, z_face, plan_r, fillet_r, x_sign, y_sign, z_sign):
    """Round where a plan corner meets the top or bottom face.

    The torus is tangent to the vertical round and to the flat face.
    Signs point out of the solid.
    """
    major = plan_r - fillet_r
    if major < 0.25 or fillet_r < 0.3:
        return shape
    cz = z_face - z_sign * fillet_r
    torus = Part.makeTorus(major, fillet_r, _v(cx, cy, cz), _v(0, 0, 1))
    pad = 0.06
    inner = major - 0.02
    ox0 = cx + x_sign * inner
    ox1 = cx + x_sign * (plan_r + pad)
    oy0 = cy + y_sign * inner
    oy1 = cy + y_sign * (plan_r + pad)
    xa, xb = (ox0, ox1) if ox0 < ox1 else (ox1, ox0)
    ya, yb = (oy0, oy1) if oy0 < oy1 else (oy1, oy0)
    if z_sign > 0:
        za, zb = cz, z_face + pad
    else:
        za, zb = z_face - pad, cz
    return _cut_round(shape, _box(xa, ya, za, xb, yb, zb).cut(torus), "round-corner")


def _round_prism_rims(shape, x0, y0, x1, y1, z0, z1, plan_r, fillet_r, top=True):
    """Round the rims of a plan-rounded prism.

    The plan radius only curves the upright edges. top=False leaves the face
    at z1 as a plane, so the arm can sit on it on the printer.
    """
    r = min(float(plan_r), (x1 - x0) / 2.0 - 0.05, (y1 - y0) / 2.0 - 0.05)
    rf = min(float(fillet_r), r - 0.2, (z1 - z0) / 2.0 - 0.2)
    if rf < 0.4:
        return shape
    picked = []
    for edge in shape.Edges:
        if edge.Length < 0.4:
            continue
        mid = edge.CenterOfMass
        on_bottom = abs(mid.z - z0) < 0.2
        on_top = top and abs(mid.z - z1) < 0.2
        if on_bottom or on_top:
            picked.append(edge)
    if picked:
        try:
            got = shape.makeFillet(rf, picked)
            if (
                got.isValid()
                and got.Solids
                and len(got.Solids) == 1
                and got.Volume < shape.Volume - 0.05
            ):
                return got
        except Exception as exc:
            print("rim fillet failed", exc)
        print("rim fillet fallback")
    if top:
        shape = _convex_round_x(shape, x0 + r, x1 - r, y0, z1, rf, -1, 1)
        shape = _convex_round_x(shape, x0 + r, x1 - r, y1, z1, rf, 1, 1)
        shape = _convex_round_y(shape, y0 + r, y1 - r, x0, z1, rf, -1, 1)
        shape = _convex_round_y(shape, y0 + r, y1 - r, x1, z1, rf, 1, 1)
    shape = _convex_round_x(shape, x0 + r, x1 - r, y0, z0, rf, -1, -1)
    shape = _convex_round_x(shape, x0 + r, x1 - r, y1, z0, rf, 1, -1)
    shape = _convex_round_y(shape, y0 + r, y1 - r, x0, z0, rf, -1, -1)
    shape = _convex_round_y(shape, y0 + r, y1 - r, x1, z0, rf, 1, -1)
    corners = (
        (x0 + r, y0 + r, -1, -1),
        (x1 - r, y0 + r, 1, -1),
        (x1 - r, y1 - r, 1, 1),
        (x0 + r, y1 - r, -1, 1),
    )
    for cx, cy, x_sign, y_sign in corners:
        if top:
            shape = _convex_corner(shape, cx, cy, z1, r, rf, x_sign, y_sign, 1)
        shape = _convex_corner(shape, cx, cy, z0, r, rf, x_sign, y_sign, -1)
    return shape


def _ear_spool_fill(lay):
    """Fill the pointed crook where the upper ear meets the spool fence.

    The ear's outer edge is a straight line and the fence is a circle, so
    the outline nicks inward. The band runs through that nick. The added
    wedge is a round tangent to both. It stays above the groove.
    """
    r = 3.0
    cx = lay["peg_x"]
    cy = lay["peg_arm_y"]
    radius = lay["peg_flange_r"]
    y_line = lay["pad_y1"] + 4.2
    fy = y_line + r
    dy = fy - cy
    reach = (radius + r) ** 2 - dy * dy
    if reach <= 1.0:
        return None
    fx = cx + math.sqrt(reach)
    # Above the ear's bottom rim round, where the ear is still full width.
    z0 = lay["z_pad0"] + 0.15 + 1.40
    z1 = lay["z_pad1"]
    if z1 - z0 < 0.8:
        return None
    vx = fx - cx
    vy = fy - cy
    norm = math.hypot(vx, vy)
    t1x = cx + radius * vx / norm
    t1y = cy + radius * vy / norm
    # Buried inside the fence and the ear so the fuse shares a real volume.
    bite = 0.55
    bx = t1x - bite * vx / norm
    by = t1y - bite * vy / norm
    qx, qy = t1x - 0.9, y_line - 0.55
    pad = 0.70
    a_line = math.atan2(y_line - fy, 0.0)
    a_spool = math.atan2(t1y - fy, t1x - fx)
    arc = _arc_dir(fx, fy, r, a_line, a_spool)
    p0 = (arc.Vertexes[0].Point.x, arc.Vertexes[0].Point.y)
    p1 = (arc.Vertexes[-1].Point.x, arc.Vertexes[-1].Point.y)
    # The short arc must run from the ear edge to the fence, not the reverse.
    if math.hypot(p0[0] - fx, p0[1] - y_line) > math.hypot(p1[0] - fx, p1[1] - y_line):
        arc = arc.reversed()
        p0, p1 = p1, p0
    edges = [
        Part.LineSegment(_v(fx, y_line - pad, 0), _v(p0[0], p0[1], 0)).toShape(),
        arc,
        Part.LineSegment(_v(p1[0], p1[1], 0), _v(bx, by, 0)).toShape(),
        Part.LineSegment(_v(bx, by, 0), _v(qx, qy, 0)).toShape(),
        Part.LineSegment(_v(qx, qy, 0), _v(fx, y_line - pad, 0)).toShape(),
    ]
    try:
        face = Part.Face(Part.Wire(edges))
    except Exception as exc:
        print("ear spool fill failed", exc)
        return None
    fill = face.extrude(_v(0, 0, z1 - z0))
    fill.translate(_v(0, 0, z0))
    if (not fill.isValid()) or fill.Volume < 0.5:
        return None
    return fill


def _gap_wall(lay):
    """Straight gap-side wall. The bracket body stays square.

    The wall is the spool's outer line, so the spool meets it on a tangent
    instead of sticking out past a corner. It runs down through the lower
    ear. Only the bottom corner is rounded.
    """
    x0 = lay["peg_x"] - lay["peg_flange_r"]
    y_ear = -(lay["pad_y1"] + 4.2)
    y_top = lay["peg_arm_y"] + 0.15
    x_in = lay["pad_x1"] - 7.0 + 0.6
    z_lo = lay["z_slot"] + 0.35
    z_hi = lay["z_pad1"]
    lower = _box(x0, y_ear, z_lo, x_in, lay["pad_y0"] + 0.45, z_hi)
    r = 3.0
    tip = _box(x0 - 0.05, y_ear - 0.05, z_lo - 0.05, x0 + r, y_ear + r, z_hi + 0.05)
    waste = tip.cut(_cyl_z(x0 + r, y_ear + r, z_lo - 0.1, z_hi + 0.1, r))
    if waste.isValid() and waste.Volume > 0.2:
        got = lower.cut(waste)
        if got.isValid() and got.Volume > lower.Volume * 0.5:
            lower = got
    upper = _box(x0, lay["pad_y0"] - 0.3, lay["z_pad0"], x_in, y_top, z_hi)
    return _fuse([lower, upper])


def _holder_web(lay):
    """One flat web from both holder rails into the barrel.

    The ears meet the hinge as one slab. The slab keeps its full section,
    so its bottom edges stay square. The crook where the upper ear meets
    the spool is filled. The lower sole stays up so the band stays clear,
    and the lid stays outside the cheek.
    """
    rail = lay["half_w"] + 0.85
    z_lo = lay["z_pad0"] + 0.15
    # Same plane as the holder top, so the arm has one flat face to print on.
    z_hi = lay["z_pad1"]
    z_dn = lay["z_slot"] + 0.35
    x_hold = lay["pad_x1"] - 7.0
    x_bar = lay["arm_x1"] - 0.45
    ear = lay["pad_y1"] + 4.2
    r = 2.2
    rim = 1.15
    upper = _round_prism_rims(
        _rounded_prism(x_hold, rail, x_bar, ear, r, z_lo, z_hi),
        x_hold, rail, x_bar, ear, z_lo, z_hi, r, rim, top=False,
    )
    # Square plan on the gap side. A radius here was the rounded cut under
    # the strip. The bottom rim stays.
    lower = _round_prism_rims(
        _box(x_hold, -ear, z_dn, x_bar, -rail, z_hi),
        x_hold, -ear, x_bar, -rail, z_dn, z_hi, r, rim, top=False,
    )
    # Inset past the rim rounds so the join does not fill the curves back in.
    inset = rim + 0.30
    y_in0 = -(ear - inset)
    y_in1 = ear - inset
    # Roof over the glass end of the slot. The pin is under the holder, so
    # this no longer has to clear a cheek blend beside the curve.
    z_lid = lay["z_slot"] + 1.05
    x_lid = lay["pad_x1"] + 0.15
    lid = _rounded_prism(x_lid, y_in0, x_bar, y_in1, 1.4, z_lid, z_hi)
    # One full slab. It bites the barrel so the knuckle is not a loose piece
    # under the holder. A round here only cut the section out of the joint.
    x_join = lay["arm_x0"]
    z_slab = lay["hz"] + lay["knuckle_r"] - 0.50
    slab = _rounded_prism(x_join, y_in0, x_bar, y_in1, 1.4, z_slab, z_hi)
    parts = [upper, lower, lid, slab, _gap_wall(lay)]
    fill = _ear_spool_fill(lay)
    if fill is not None:
        parts.append(fill)
    return _fuse(parts)


def _exit_ramp_floor(lay):
    """Floor across the exit ramp, from the holder onto the lid.

    The holder ends before the shoulders meet, so the ramp opens into a
    slot. That slot runs past the strip, out to the rails, and through the
    floor. This closes it. The top stays on the feed curve, lifted only
    where the gap cheek would otherwise leave the floor too thin to print.
    The cheek keeps its clearance.
    """
    radius = FEELER_R
    x_arc = lay["pad_x0"] + 0.50
    z_arc = lay["z_slot"]
    # Knuckle only. The blend crown is cut away on the base, under this
    # curve. Clearing that blend lifted the floor into the slot.
    cheek_r = lay["knuckle_r"]
    hz = lay["hz"]
    x_cheek = lay["base_a0"]
    clear = 0.52
    thick = 0.50
    rise = 0.40
    x0 = lay["pad_x1"] - 0.55
    # The pin is under the holder, not at the end of this curve. Stop the
    # floor just past the glass end of the bend. The feed uses the same rise.
    reach = lay["z_pad1"] + 0.55 - lay["z_slot"]
    rc = radius - 1.41
    cos_phi = min(0.98, max(0.30, (radius - reach) / rc))
    x1 = x_arc + radius * math.sin(math.acos(cos_phi)) + 0.40

    def arc_z(x):
        s = max(-1.0, min(1.0, (x - x_arc) / radius))
        c = math.sqrt(max(0.0, 1.0 - s * s))
        return z_arc + radius * (1.0 - c)

    def safe_z(x):
        dx = x_cheek - x
        if dx >= clear:
            return z_arc - 0.20
        dx = max(dx, 0.0)
        dr = math.sqrt(max(clear * clear - dx * dx, 0.0))
        return hz + cheek_r + dr

    n = 24
    bottom = []
    top = []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / float(n)
        z_floor = arc_z(x)
        z_lo = safe_z(x)
        z_hi = max(z_floor, z_lo + thick)
        z_hi = min(z_hi, z_floor + rise)
        if z_hi < z_lo + 0.20:
            z_hi = z_lo + 0.20
        bottom.append((x, z_lo))
        top.append((x, z_hi))
    poly = bottom + list(reversed(top))
    rail = lay["half_w"] + 0.85
    return _extrude_y(-(rail + 0.45), rail + 0.45, poly)


def make_arm(p, lay):
    hy, hz = lay["hy"], lay["hz"]
    w = lay["half_w"]
    knuckle = _cyl_x(lay["arm_x0"], lay["arm_x1"], hy, hz, lay["arm_r"])
    # No fat blend. It would drop through the rubber. The web bites the barrel.
    # Square plan. A radius on the gap-side corners cut two scoops out of the
    # left edge, beside the strip. The bottom rim stays.
    holder = _round_prism_rims(
        _box(lay["pad_x0"], lay["pad_y0"], lay["z_pad0"], lay["pad_x1"], lay["pad_y1"], lay["z_pad1"]),
        lay["pad_x0"], lay["pad_y0"], lay["pad_x1"], lay["pad_y1"],
        lay["z_pad0"], lay["z_pad1"], 2.0, 1.35, top=False,
    )
    # The barrel is a plain cylinder. A fillet walk on it has no straight edge.
    web = knuckle
    # Spool the bands pull on. Plain stack. The hinge cylinder is the catch.
    hook = _arm_spool(lay)
    # Block out to the lever. Flat face, not a round finger.
    cam = _switch_cam(lay)
    # Neck after the fillet walk. The loft edges have no line type the walk wants.
    neck = _holder_web(lay)
    shape = _fuse([web, holder, neck, cam, hook])
    # Teardrop toward the door. The STL is flipped so the point is up off the bed.
    shape = shape.cut(_pin_hole_x(
        lay["arm_x0"] - 0.3, lay["arm_x1"] + 0.3, hy, hz, lay["arm_bore_r"], up=-1.0,
    ))
    # Slot for the strip. The gap end stays the square slit. Past it, one
    # bend joins that opening to the glass opening.
    t = p["ruler_thick_mm"]
    z0 = lay["z_slot"]
    z1 = z0 + t + 0.70
    y0, y1 = hy - w - 0.4, hy + w + 0.4
    # The gap-side wall sits on the spool's outer line, proud of the holder face.
    # The mouth through that wall stays square. Past it, one long bend joins
    # that opening to the glass opening.
    x_open = min(lay["pad_x0"], lay["peg_x"] - lay["peg_flange_r"]) - 0.2
    bend, x_curve = _feeler_feed(lay, y0, y1, z0, z1)
    shape = shape.cut(_box(x_open, y0, z0, x_curve + 0.20, y1, z1))
    # The tab drops into the notch, and that notch's gap-side lip stays.
    shape = shape.cut(_box(
        lay["pad_x1"] - 5.4, y0, lay["z_pad0"] + 0.6,
        lay["pad_x1"] - 3.4, y1, z1 + 0.05,
    ))
    shape = shape.cut(bend)
    # After the bend, so the exit floor can sit on the curve and still
    # clear the gap cheek. Closes the slot that ran past the strip.
    shape = _fuse([shape, _exit_ramp_floor(lay)])
    lay["slot_z0"] = z0
    lay["slot_z1"] = z1
    return shape


def _feeler_feed(lay, y0, y1, z0, z1):
    """One gentler bend from the square gap slit out the glass opening.

    The floor starts tangent to the slot. The strip can be pushed in one
    opening and out the other. Nothing is cut below the floor.
    """
    h = max(z1 - z0, 0.8)
    radius = FEELER_R
    x0 = lay["pad_x0"] + 0.50
    rc = radius - h
    z_hi = lay["z_pad1"] + 0.55
    cz = z0 + radius
    cos_phi = (radius - (z_hi - z0)) / rc
    cos_phi = min(0.98, max(0.30, cos_phi))
    phi = math.acos(cos_phi)
    steps = 28
    floor = []
    ceil = []
    for i in range(steps + 1):
        a = phi * i / float(steps)
        s, c = math.sin(a), math.cos(a)
        floor.append((x0 + radius * s, cz - radius * c))
        ceil.append((x0 + rc * s, cz - rc * c))
    mouth = steps
    for i, (_x, z) in enumerate(ceil):
        if z >= lay["z_pad1"] - 1.05:
            mouth = i
            break
    poly = list(floor)
    poly.append((floor[-1][0] + 0.35, z_hi))
    poly.append((ceil[mouth][0], z_hi))
    for i in range(mouth, -1, -1):
        poly.append(ceil[i])
    return _extrude_y(y0, y1, poly), x0


def _arc_ccw(cx, cy, radius, a0, a1):
    """CCW arc. a1 is moved past a0 by full turns if needed."""
    while a1 <= a0 + 1e-9:
        a1 += 2.0 * math.pi
    circle = Part.Circle(_v(cx, cy, 0), _v(0, 0, 1), radius)
    return Part.ArcOfCircle(circle, a0, a1).toShape()


def _arc_dir(cx, cy, radius, a_from, a_to):
    """Arc from a_from to a_to, taking the shorter sweep."""
    sweep = (a_to - a_from) % (2.0 * math.pi)
    if sweep <= math.pi + 1e-9:
        return _arc_ccw(cx, cy, radius, a_from, a_from + sweep)
    back = (a_from - a_to) % (2.0 * math.pi)
    return _arc_ccw(cx, cy, radius, a_to, a_to + back).reversed()


def _seg(p, q):
    if math.hypot(q[0] - p[0], q[1] - p[1]) < 0.03:
        return None
    return Part.LineSegment(_v(p[0], p[1], 0), _v(q[0], q[1], 0)).toShape()


def _ang(cx, cy, p):
    return math.atan2(p[1] - cy, p[0] - cx)


def _bulge_arc(cx, cy, radius, p0, p1, bulge):
    """Arc from p0 to p1 that passes through the given direction from the center."""
    a0 = _ang(cx, cy, p0)
    a1 = _ang(cx, cy, p1)
    sweep = (a1 - a0) % (2.0 * math.pi)
    if (bulge - a0) % (2.0 * math.pi) <= sweep + 1e-7:
        return _arc_ccw(cx, cy, radius, a0, a0 + sweep)
    back = (a0 - a1) % (2.0 * math.pi)
    return _arc_ccw(cx, cy, radius, a1, a1 + back).reversed()


def _corner_arc(cx, cy, radius, a0, a1):
    """CCW corner arc. a0 and a1 are the incoming and outgoing angles."""
    return _arc_ccw(cx, cy, radius, a0, a1)


def _fillet_touch(center, other, radius):
    """Point on the fillet circle in the direction of other."""
    vx = other[0] - center[0]
    vy = other[1] - center[1]
    n = math.hypot(vx, vy)
    return (center[0] + radius * vx / n, center[1] + radius * vy / n)


def _probe_pair(center, on_arc):
    """A point just inside the fillet and a point just outside it."""
    vx = on_arc[0] - center[0]
    vy = on_arc[1] - center[1]
    n = math.hypot(vx, vy)
    ux, uy = vx / n, vy / n
    solid = (on_arc[0] + 0.40 * ux, on_arc[1] + 0.40 * uy)
    air = (on_arc[0] - 0.40 * ux, on_arc[1] - 0.40 * uy)
    return solid, air


def _relay_clamp_plan(lay):
    """Bar over the relay edge. The collar hangs off the lower side."""
    cx = lay["relay_clamp_x"]
    cy = lay["relay_clamp_y"]
    yb = lay["relay_y0"] - 0.8
    yt = lay["relay_y0"] + 4.4
    half = CLAMP_RELAY_HALF
    return {
        "side": "s",
        "cx": cx,
        "cy": cy,
        "bar": (cx - half, yb, cx + half, yt),
        "collar_r": CLAMP_EAR_R,
        "corner_r": CLAMP_CORNER_R,
        "fillet_r": CLAMP_RELAY_FILLET,
    }


def _arc_pick(cx, cy, radius, p_from, p_to, prefer_short):
    """Arc from p_from to p_to. prefer_short takes the minor sweep."""
    a0 = _ang(cx, cy, p_from)
    a1 = _ang(cx, cy, p_to)
    sweep = (a1 - a0) % (2.0 * math.pi)
    if sweep < 1e-8:
        sweep = 2.0 * math.pi
    if prefer_short == (sweep <= math.pi + 1e-9):
        return _arc_ccw(cx, cy, radius, a0, a0 + sweep)
    back = (a0 - a1) % (2.0 * math.pi)
    if back < 1e-8:
        back = 2.0 * math.pi
    return _arc_ccw(cx, cy, radius, a1, a1 + back).reversed()


def _hline_fillet(cx, cy, cr, y_line, above, rf):
    """Fillet tangent to the collar and to the horizontal line y=y_line.

    above True puts the fillet center above the line (a bottom edge).
    The fillet sits to the right of the collar.
    """
    fy = y_line + rf if above else y_line - rf
    dy = fy - cy
    reach = (cr + rf) ** 2 - dy * dy
    if reach <= 0.4:
        raise RuntimeError("ESP clamp fillet does not reach the tongue")
    fx = cx + math.sqrt(reach)
    dist = cr + rf
    on_circle = (cx + cr * (fx - cx) / dist, cy + cr * (fy - cy) / dist)
    on_line = (fx, y_line)
    return (fx, fy), on_circle, on_line


def _esp_clamp_edges(plan):
    """Collar on the USB side, tongue on the bare lower corner, tangent fillets."""
    cx, cy = plan["cx"], plan["cy"]
    cr = plan["collar_r"]
    rf = plan["fillet_r"]
    y_lo, y_hi, x_tip = plan["tongue"]
    rb = plan["corner_r"]
    # Centers sit in the air beside the tongue, same convention as the relay fillet.
    top_c, top_circle, top_line = _hline_fillet(cx, cy, cr, y_hi, True, rf)
    bot_c, bot_circle, bot_line = _hline_fillet(cx, cy, cr, y_lo, False, rf)
    if top_line[0] > x_tip - rb - 0.4 or bot_line[0] > x_tip - rb - 0.4:
        raise RuntimeError("ESP clamp tongue is too short for its fillets")
    edges = []

    def add(edge):
        if edge is not None:
            edges.append(edge)

    add(_seg(bot_line, (x_tip - rb, y_lo)))
    add(_corner_arc(x_tip - rb, y_lo + rb, rb, -math.pi / 2.0, 0.0))
    add(_seg((x_tip, y_lo + rb), (x_tip, y_hi - rb)))
    add(_corner_arc(x_tip - rb, y_hi - rb, rb, 0.0, math.pi / 2.0))
    add(_seg((x_tip - rb, y_hi), top_line))
    add(_arc_pick(*top_c, rf, top_line, top_circle, True))
    add(_arc_pick(cx, cy, cr, top_circle, bot_circle, False))
    add(_arc_pick(*bot_c, rf, bot_circle, bot_line, True))
    plan["fillet_center"] = top_c
    mid = _arc_pick(*top_c, rf, top_line, top_circle, True)
    u = (mid.FirstParameter + mid.LastParameter) * 0.5
    p = mid.valueAt(u)
    solid, air = _probe_pair(top_c, (p.x, p.y))
    plan["probe_solid"] = solid
    plan["probe_air"] = air
    plan["probe_corner_air"] = (x_tip - 0.18, y_lo + 0.18)
    return edges


def _esp_clamp_plan(lay):
    """Tongue on the bare USB corner. The collar stays off the port."""
    y0 = lay["esp_y0"]
    x0 = lay["esp_x0"]
    plan = {
        "cx": lay["clamp_x"],
        "cy": lay["clamp_y"],
        "collar_r": CLAMP_EAR_R,
        # 0.80 leaves a straight tip. 1.3 does not fit once the tongue
        # moves inboard of the deeper corner clip.
        "corner_r": 0.80,
        "fillet_r": CLAMP_ESP_FILLET,
        # Inboard of the lower clip, which reaches 3.6 mm onto the board.
        "tongue": (y0 + 4.05, y0 + 6.40, x0 + 5.6),
    }
    plan["edges"] = _esp_clamp_edges(plan)
    return plan


def _lobe_edges(plan):
    """Outline of a rounded bar with a circular collar and fillet blends."""
    x0, y0, x1, y1 = plan["bar"]
    cx, cy = plan["cx"], plan["cy"]
    cr = plan["collar_r"]
    rb = plan["corner_r"]
    rf = plan["fillet_r"]
    edges = []

    def add(edge):
        if edge is not None:
            edges.append(edge)

    if plan["side"] == "s":
        dy = y0 - rf - cy
        dx = math.sqrt((cr + rf) ** 2 - dy * dy)
        fl = (cx - dx, y0 - rf)
        fr = (cx + dx, y0 - rf)
        t_line_l = (cx - dx, y0)
        t_line_r = (cx + dx, y0)
        t_circ_l = _fillet_touch(fl, (cx, cy), rf)
        t_circ_r = _fillet_touch(fr, (cx, cy), rf)
        add(_arc_dir(*fl, rf, _ang(*fl, t_line_l), _ang(*fl, t_circ_l)))
        add(_bulge_arc(cx, cy, cr, t_circ_l, t_circ_r, -math.pi / 2.0))
        add(_arc_dir(*fr, rf, _ang(*fr, t_circ_r), _ang(*fr, t_line_r)))
        add(_seg(t_line_r, (x1 - rb, y0)))
        add(_corner_arc(x1 - rb, y0 + rb, rb, -math.pi / 2.0, 0.0))
        add(_seg((x1, y0 + rb), (x1, y1 - rb)))
        add(_corner_arc(x1 - rb, y1 - rb, rb, 0.0, math.pi / 2.0))
        add(_seg((x1 - rb, y1), (x0 + rb, y1)))
        add(_corner_arc(x0 + rb, y1 - rb, rb, math.pi / 2.0, math.pi))
        add(_seg((x0, y1 - rb), (x0, y0 + rb)))
        add(_corner_arc(x0 + rb, y0 + rb, rb, math.pi, 3.0 * math.pi / 2.0))
        add(_seg((x0 + rb, y0), t_line_l))
        plan["fillet_center"] = fl
    else:
        dx = x0 - rf - cx
        dy = math.sqrt((cr + rf) ** 2 - dx * dx)
        fu = (x0 - rf, cy + dy)
        fd = (x0 - rf, cy - dy)
        t_line_u = (x0, cy + dy)
        t_line_d = (x0, cy - dy)
        t_circ_u = _fillet_touch(fu, (cx, cy), rf)
        t_circ_d = _fillet_touch(fd, (cx, cy), rf)
        add(_arc_dir(*fu, rf, _ang(*fu, t_line_u), _ang(*fu, t_circ_u)))
        add(_bulge_arc(cx, cy, cr, t_circ_u, t_circ_d, math.pi))
        add(_arc_dir(*fd, rf, _ang(*fd, t_circ_d), _ang(*fd, t_line_d)))
        add(_seg(t_line_d, (x0, y0 + rb)))
        add(_corner_arc(x0 + rb, y0 + rb, rb, math.pi, 3.0 * math.pi / 2.0))
        add(_seg((x0 + rb, y0), (x1 - rb, y0)))
        add(_corner_arc(x1 - rb, y0 + rb, rb, -math.pi / 2.0, 0.0))
        add(_seg((x1, y0 + rb), (x1, y1 - rb)))
        add(_corner_arc(x1 - rb, y1 - rb, rb, 0.0, math.pi / 2.0))
        add(_seg((x1 - rb, y1), (x0 + rb, y1)))
        add(_corner_arc(x0 + rb, y1 - rb, rb, math.pi / 2.0, math.pi))
        add(_seg((x0, y1 - rb), t_line_u))
        plan["fillet_center"] = fu
    edge = edges[0]
    u = (edge.FirstParameter + edge.LastParameter) * 0.5
    p = edge.valueAt(u)
    solid, air = _probe_pair(plan["fillet_center"], (p.x, p.y))
    plan["probe_solid"] = solid
    plan["probe_air"] = air
    plan["probe_corner_air"] = (x1 - 0.18, y0 + 0.18)
    return edges


def _round_top_rim(shape, z1, radius):
    """Soften the top edge. The bottom stays flat so it sits on the board."""
    picked = []
    for edge in shape.Edges:
        if edge.Length < 0.4:
            continue
        if abs(edge.CenterOfMass.z - z1) < 0.08:
            picked.append(edge)
    if not picked:
        return shape
    try:
        got = shape.makeFillet(radius, picked)
    except Exception as exc:
        print("clamp rim failed", exc)
        return shape
    if got.isValid() and got.Solids and len(got.Solids) == 1 and got.Volume > 0:
        return got
    print("clamp rim failed")
    return shape


def _clamp_body(plan, z0, z1):
    """One plate. The collar flows into the bar through fillets."""
    edges = _lobe_edges(plan)
    face = Part.Face(Part.Wire(edges))
    solid = face.extrude(_v(0, 0, z1 - z0))
    solid.translate(_v(0, 0, z0))
    solid = _round_top_rim(solid, z1, 0.55)
    return solid.cut(_button_seat(plan["cx"], plan["cy"], z0, z1))


def _relay_jumper_box(lay):
    """High/low shunt at the input end, above the clamp bar.

    The bar covers only the first 4.4 mm of the lower edge. The shunt sits
    further onto the board, so the bar does not need a notch.
    """
    z = lay["relay_pcb_z1"]
    return _box(
        lay["relay_x0"] + 4.0, lay["relay_y0"] + 5.2, z + 0.2,
        lay["relay_x0"] + 16.0, lay["relay_y0"] + 12.0, z + 10.0,
    )


def make_relay_clamp(p, lay):
    """Bar that pins the lower edge of the relay. The collar clears an M3 button head.

    The bar sits on the gap half of that edge. It stops short of the
    high/low jumper, so the bar is one solid piece.
    """
    z0 = lay["relay_seat_z"]
    z1 = z0 + CLAMP_THICK_MM
    lay["relay_clamp_z1"] = z1
    return _clamp_body(_relay_clamp_plan(lay), z0, z1)


def make_relay(p, lay):
    """Listing outline. The cube and the terminal block are the usual places, not a caliper drawing."""
    z0 = lay["relay_pcb_z0"]
    x0, y0 = lay["relay_x0"], lay["relay_y0"]
    x1, y1 = lay["relay_x1"], lay["relay_y1"]
    pcb = _box(x0, y0, z0, x1, y1, z0 + 1.6)
    top = z0 + p["relay_height_mm"]
    body = _box(x0 + 16.0, y0 + 6.5, z0 + 1.6, x0 + 36.0, y1 - 6.5, top)
    term = _box(x1 - 11.0, y0 + 8.0, z0 + 1.6, x1 - 1.2, y1 - 8.0, z0 + 10.0)
    return pcb, body, term


def make_esp_clamp(p, lay):
    """Tongue on the bare USB corner. The collar clears an M3 button head.

    The tongue misses both pin rows and the USB jack. The collar sits below
    the port, so the plug and the cable stay clear.
    """
    plan = _esp_clamp_plan(lay)
    z0 = lay["clamp_seat_z"]
    z1 = z0 + CLAMP_THICK_MM
    lay["clamp_z1"] = z1
    face = Part.Face(Part.Wire(plan["edges"]))
    if face.isValid() is False or face.Area < 10.0:
        raise RuntimeError("ESP clamp outline did not close")
    solid = face.extrude(_v(0, 0, z1 - z0))
    solid.translate(_v(0, 0, z0))
    solid = _round_top_rim(solid, z1, 0.55)
    return solid.cut(_button_seat(plan["cx"], plan["cy"], z0, z1))


def make_ruler(p, lay, spin_deg):
    """Installed strip. No holes.

    The flat sits in the slot and the tab locks in the notch. The elbow and
    the leg hang in the gap. The curve past the flat is the feed path.
    """
    hy = lay["hy"]
    w = lay["half_w"]
    t = p["ruler_thick_mm"]
    z0 = lay["slot_z0"] + 0.15
    # The ramp floor is still under the strip here. Further along it climbs.
    flat = _box(0.5, hy - w, z0, lay["pad_x1"] - 4.2, hy + w, z0 + t)
    tab_x0 = lay["pad_x1"] - 5.1
    tab = _box(tab_x0, hy - w, lay["z_pad0"] + 0.9, tab_x0 + t, hy + w, z0 + t)
    leg_x0 = lay["leg_x0"]
    leg_x1 = lay["leg_x1"]
    elbow = _box(leg_x1, hy - w, z0 - 0.8, 0.6, hy + w, z0 + t)
    leg = _box(leg_x0, hy - w, -p["ruler_into_gap_mm"], leg_x1, hy + w, z0 + t)
    shape = _fuse([flat, tab, elbow, leg])
    if spin_deg:
        shape = _spin_x(shape, lay["hy"], lay["hz"], spin_deg)
    return shape


def _lever_blade(lay):
    """Straight blade from the hinge, sloping toward the door.

    The contact is 12 mm down the blade. The rest of the 59 mm lever is
    drawn so a flat blade is not hiding a hit on the plate.
    """
    ang = lay["lever_ang"]
    y0 = lay["lever_hinge_y"]
    z0 = lay["lever_hinge_z"]
    length = lay["lever_len"]
    thick = 1.0
    dy = -math.cos(ang)
    dz = -math.sin(ang)
    ny = math.sin(ang) * thick
    nz = math.cos(ang) * thick
    # Door-side face is the one the finger pushes. ny, nz point out from the door.
    y_a, z_a = y0, z0
    y_b = y0 + dy * length
    z_b = z0 + dz * length
    # Thickness runs from the door face back to the hinge line.
    pts = [
        (y_a - ny, z_a - nz),
        (y_b - ny, z_b - nz),
        (y_b, z_b),
        (y_a, z_a),
    ]
    return _extrude_x(lay["lever_x0"], lay["lever_x1"], pts)


def make_switch(p, lay):
    """V-153-1C25 above the hinge. The lever hangs down to the finger.

    The finger pushes the lever outward, into the body. Terminals are on the
    top. The plunger is on the door face, next to the hinge.
    """
    body = _box(
        lay["body_x0"], lay["body_y0"], lay["body_z0"],
        lay["body_x1"], lay["body_y1"], lay["body_z1"],
    )
    for yc, zc in zip(lay["hole_ys"], lay["hole_zs"]):
        body = body.cut(_cyl_x(
            lay["body_x0"] - 0.3, lay["body_x1"] + 0.3, yc, zc, 1.6,
        ))
    mid_x = (lay["body_x0"] + lay["body_x1"]) / 2.0
    plunger = _box(
        mid_x - 2.2,
        lay["body_y0"] + 1.4,
        lay["body_z0"] - 0.15,
        mid_x + 2.2,
        lay["body_y0"] + 6.2,
        lay["body_z0"] + 1.5,
    )
    body = body.fuse(plunger)
    lever = _lever_blade(lay)
    terms = []
    y_term = lay["body_y1"]
    z_mid = lay["hole_z"]
    for dx in (-2.4, 0.0, 2.4):
        cx = mid_x + dx
        terms.append(_box(cx - 0.6, y_term, z_mid - 2.6, cx + 0.6, y_term + 5.0, z_mid + 2.6))
    return body, lever, terms


def make_esp(p, lay):
    z0 = lay["esp_pcb_z0"]
    y0, y1 = lay["esp_y0"], lay["esp_y1"]
    x0, x1 = lay["esp_x0"], lay["esp_x1"]
    pcb = _box(x0, y0, z0, x1, y1, z0 + 1.6)
    # Shield is narrower than the board. The pin rows stay outside it.
    inset = 5.0
    can = _box(x1 - 17.2, y0 + inset, z0 + 1.6, x1 - 1.6, y1 - inset, z0 + 4.6)
    usb_y = (y0 + y1) / 2.0
    usb = _box(x0 - 1.2, usb_y - 4.0, z0 + 0.15, x0 + 5.5, usb_y + 4.0, z0 + 3.2)
    return pcb, can, usb


def _reference_filament(p, lay, pin_r):
    """Filament on the bore, then up the ramp, stopping at the lip."""
    hy, hz = lay["hy"], lay["hz"]
    arc = _filament_ramp_points(lay)
    pts = [(lay["axle_x0"] + 0.08, hz)]
    for x, z in arc:
        if x > pts[-1][0] + 0.40:
            pts.append((x, z + pin_r))
    parts = []
    for (x, z) in pts:
        parts.append(Part.makeSphere(pin_r, _v(x, hy, z)))
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        a = _v(x0, hy, z0)
        b = _v(x1, hy, z1)
        parts.append(Part.makeCylinder(pin_r, b.sub(a).Length, a, b.sub(a)))
    return _fuse(parts)


def make_reference(p, lay):
    depth = lay["depth"]
    y0 = min(lay["plate_y0"], lay["hook_base_y"], lay["relay_y0"]) - 14.0
    y1 = lay["plate_y1"] + 8.0
    stile = _box(0.0, y0, -depth, p["stile_width_mm"], y1, 0.0)
    pocket = _box(0.0, -12.0, -depth + 4.0, 16.0, 32.0, -5.0)
    stile = stile.cut(pocket)
    glass = _box(p["stile_width_mm"], y0, -depth + 6.0, p["stile_width_mm"] + 18.0, y1, -6.0)
    other = _box(-lay["gap"] - 12.0, y0, -depth, -lay["gap"], y1, 0.0)
    th = p["tongue_height_mm"]
    travel = p["tongue_travel_mm"]
    tz0, tz1 = -p["ruler_into_gap_mm"] + 1.0, -3.0
    tongue_down = _box(lay["tongue_x0"], -th - 8.0, tz0, lay["tongue_x1"], -8.0, tz1)
    tongue_up = _box(lay["tongue_x0"], -th - 8.0 + travel, tz0, lay["tongue_x1"], -8.0 + travel, tz1)
    pin_r = p["filament_mm"] / 2.0
    pin = _reference_filament(p, lay, pin_r)
    # Two bands in the spool grooves, on the plastic. A compound keeps both
    # loops; fusing disjoint bands dropped all but one.
    spring = Part.Compound([
        _band_on_spools(lay, shift)
        for shift in (-lay["hook_stack"], lay["hook_stack"])
    ])
    strips = [
        _box(4.0, lay["plate_y0"] + 4.0, -0.6, 18.0, lay["plate_y0"] + 16.0, 0.0),
        _box(lay["plate_x1"] - 20.0, lay["hy"] + 4.0, -0.6, lay["plate_x1"] - 4.0, lay["hy"] + 18.0, 0.0),
        _box(lay["relay_x0"] + 6.0, lay["relay_y0"] + 3.0, -0.6, lay["relay_x1"] - 6.0, lay["relay_y0"] + 16.0, 0.0),
    ]
    return {
        "stile": stile,
        "glass": glass,
        "other": other,
        "tongue_down": tongue_down,
        "tongue_up": tongue_up,
        "pin": pin,
        "spring": spring,
        "strips": strips,
    }


def _band_work(y, z, yb, zb, hy, hz):
    """Virtual work of a pull toward (yb, zb). Negative resists a positive rock."""
    fy = yb - y
    fz = zb - z
    return (y - hy) * fz - (z - hz) * fy


def _common(a, b):
    try:
        common = a.common(b)
        return common.Volume
    except Exception:
        return 0.0


def _gap(a, b):
    try:
        dist, _, _ = a.distToShape(b)
        return dist
    except Exception:
        return -1.0


def _check(shapes, lay):
    warnings = list(lay["warnings"])
    report = []
    for name in ("Print_base", "Print_arm", "Print_esp_clamp", "Print_relay_clamp"):
        shape = shapes[name]
        solids = getattr(shape, "Solids", [])
        report.append("%s  valid=%s  solids=%d  vol=%.0f" % (name, shape.isValid(), len(solids), shape.Volume))
        if not shape.isValid() or shape.Volume <= 0 or len(solids) != 1:
            warnings.append("%s is not a single valid solid." % name)
    base = shapes["Print_base"]
    if base.BoundBox.ZMin < -0.05:
        warnings.append("Base drops below the door face (z=%.2f)." % base.BoundBox.ZMin)
    if base.BoundBox.XMin < -0.05:
        # The gap knuckle nose is the only plastic allowed past the meeting edge.
        end_x = lay.get("hinge_end_x")
        allowed = None
        if end_x is not None and end_x < 0.0:
            nose = _cyl_x(
                end_x - 0.05, 0.20, lay["hy"], lay["hz"], lay["knuckle_r"] + 0.20,
            )
            # The buttress under the nose is the other plastic past the edge.
            butt = _box(
                end_x - 0.05, lay["hy"] - 2.7, -0.2,
                0.20, lay["hy"] + 2.7, 12.4,
            )
            allowed = _fuse([nose, butt])
        past = _box(-80.0, -400.0, -5.0, -0.05, 80.0, 80.0)
        extra = past if allowed is None else past.cut(allowed)
        if _common(base, extra) > 1.0:
            warnings.append("Base crosses into the gap (x=%.2f)." % base.BoundBox.XMin)
    if base.BoundBox.XMax > lay["stile_w"] + 0.05:
        # Only the two antenna-corner stops may cross the stile. They locate
        # the D1 mini. The middle of that end stays open for the radio.
        y0, y1 = lay["esp_y0"], lay["esp_y1"]
        allowed = _box(
            lay["stile_w"] - 0.2, y0 - 2.6, -0.2,
            lay["esp_x1"] + 1.9, y1 + 2.6,
            lay["esp_pcb_z1"] + ESP_WALL_ABOVE + 0.6,
        )
        past = _box(lay["stile_w"] + 0.05, -300.0, -2.0, 100.0, 40.0, 80.0)
        if _common(base, past.cut(allowed)) > 1.0:
            warnings.append("Base hangs past the metal face (x=%.2f)." % base.BoundBox.XMax)
        report.append("base xmax %.2f, antenna stops past the stile" % base.BoundBox.XMax)
    stile_w = lay["plate_x1"] + lay.get("margin_note", 0)
    # Ruler must miss the stile and the pocket (x>0 and z<0).
    ruler = shapes["Ref_ruler"]
    stile = shapes["Ref_stile"]
    hit = _common(ruler, stile)
    report.append("ruler vs stile overlap %.3f mm^3" % hit)
    if hit > 0.5:
        warnings.append("Ruler intersects the stile (%.2f mm^3)." % hit)
    swung = shapes["Ghost_ruler"]
    hit_up = _common(swung, stile)
    report.append("swung ruler vs stile overlap %.3f mm^3" % hit_up)
    if hit_up > 0.5:
        warnings.append("Swung ruler intersects the stile.")
    # Tip in the gap: some of the ruler has x<0 and z<0, none of that region has x>0.
    bb = ruler.BoundBox
    report.append(
        "ruler bbox x %.1f..%.1f  y %.1f..%.1f  z %.1f..%.1f"
        % (bb.XMin, bb.XMax, bb.YMin, bb.YMax, bb.ZMin, bb.ZMax)
    )
    if bb.ZMin >= -2.0:
        warnings.append("Bent end does not reach into the gap.")
    arm_gap = _gap(shapes["Print_arm"], shapes["Print_base"])
    report.append("arm to base gap %.2f mm" % arm_gap)
    if arm_gap < 0.10:
        warnings.append("Arm hits the base (gap %.2f mm)." % arm_gap)
    # Lug versus lever, rest and swung.
    rest_gap = _gap(shapes["lug"], shapes["Ref_lever"])
    press = _common(shapes["lug_swung"], shapes["Ref_lever"])
    report.append("lever gap at rest %.2f mm   press volume at swing %.2f mm^3" % (rest_gap, press))
    if rest_gap < 0.4:
        warnings.append("Lever is already pressed at rest (gap %.2f mm). Raise switch_slide_x_mm." % rest_gap)
    ang = lay["lever_ang"]
    tip_z = lay["lever_hinge_z"] - lay["lever_len"] * math.sin(ang) - math.cos(ang)
    tip_y = lay["lever_hinge_y"] - lay["lever_len"] * math.cos(ang)
    report.append(
        "lever leaves the hinge at %.0f deg, tip y %.1f z %.1f, plate top %.1f"
        % (math.degrees(ang), tip_y, tip_z, lay["pz"])
    )
    if tip_z < lay["pz"] + 2.0:
        warnings.append("Switch lever goes into the plate (tip z %.1f)." % tip_z)
    for name in ("Print_base", "Print_arm"):
        hit = _common(shapes["Ref_lever"], shapes[name])
        if hit > 0.2:
            warnings.append("Switch lever hits %s (%.1f mm^3)." % (name, hit))
    if press < 0.2:
        warnings.append("Full rock does not reach the lever. Lower switch_slide_x_mm.")
    if press > 80.0:
        warnings.append("Rock crushes the lever (%.0f mm^3). Raise switch_slide_x_mm." % press)
    # The lug box is the designed contact. The web behind it must not join that crush.
    arm_press = _common(shapes["Ghost_arm"], shapes["Ref_lever"])
    body_hit = _common(shapes["Ghost_arm"], shapes["Ref_switch"])
    report.append("full arm press %.2f mm^3   arm vs switch body %.2f mm^3" % (arm_press, body_hit))
    if arm_press > 40.0:
        warnings.append("Rock crushes the lever with the arm, not just the lug (%.0f mm^3)." % arm_press)
    if body_hit > 0.5:
        warnings.append("Rocked arm hits the switch body.")
    report.append(
        "feeler rises %.1f mm at %.0f deg and finishes at z=%.2f (gap depth is z<0)"
        % (lay["tip_rise"], lay["swing"], lay["tip_swing_z"])
    )
    report.append(
        "switch holes at y %.1f z %.1f and y %.1f z %.1f   offset x=%+.1f y=%+.1f"
        % (
            lay["hole_ys"][0], lay["hole_zs"][0],
            lay["hole_ys"][1], lay["hole_zs"][1],
            lay["sx"], lay["sy"],
        )
    )
    dy = lay["hole_ys"][1] - lay["hole_ys"][0]
    dz = lay["hole_zs"][1] - lay["hole_zs"][0]
    if abs(dy - 22.2) > 0.25 or abs(abs(dz) - 10.3) > 0.25:
        warnings.append(
            "Switch holes are not the 22.2 by 10.3 diagonal (dy %.2f dz %.2f)."
            % (dy, dz)
        )
    # hole_ys[0] is the lever-hinge end. That hole is the outside one.
    if lay["hole_zs"][0] <= lay["hole_zs"][1]:
        warnings.append("Switch hole by the lever hinge is still toward the door.")
    hole_x = (lay["wall_x0"] + lay["wall_x1"]) / 2.0
    body_x = (lay["body_x0"] + lay["body_x1"]) / 2.0
    sw = shapes.get("Ref_switch")
    for yc, zc in zip(lay["hole_ys"], lay["hole_zs"]):
        if _solid_at(base, hole_x, yc, zc):
            warnings.append("Switch insert hole is filled.")
        if not _solid_at(base, hole_x, yc, zc + 4.6):
            warnings.append("Switch insert roof breaks out of the block.")
        if sw is not None and _solid_at(sw, body_x, yc, zc):
            warnings.append("Switch body hole is filled.")
    # M3x16 enters the insert and stops before the closed gap face.
    x_head = lay["body_x1"] + 3.2
    tip_x = x_head - _switch_screw_overall()
    pocket_end = lay["wall_x1"] - INSERT_SWITCH_DEPTH - 0.4
    into = lay["wall_x1"] - tip_x
    spare = tip_x - pocket_end
    hook_clear = tip_x - lay["hook_x1"]
    report.append(
        "switch screw M3x%.0f tip x=%.2f, %.2f mm into the block, %.2f mm spare, %.2f mm clear of the spool"
        % (SWITCH_SCREW_UNDER_HEAD_MM, tip_x, into, spare, hook_clear)
    )
    if into < INSERT_LEN_MM - 0.3:
        warnings.append(
            "Switch screw does not reach through the insert (%.2f mm into the block)." % into
        )
    if spare < 0.4:
        warnings.append(
            "Switch screw bottoms in the insert hole (%.2f mm spare)." % spare
        )
    if tip_x < lay["wall_x0"] + 0.6:
        warnings.append("Switch screw comes out the gap side of the block.")
    if hook_clear < 0.3:
        warnings.append(
            "Switch screw reaches the spool (clearance %.2f mm)." % hook_clear
        )
    for yc, zc in zip(lay["hole_ys"], lay["hole_zs"]):
        screw = _screw_x(x_head, yc, zc, _switch_screw_overall())
        for part in ("Print_arm", "Print_base", "Ghost_arm"):
            hit = _common(screw, shapes[part])
            if hit > 0.01:
                warnings.append("Switch screw hits %s (%.2f mm^3)." % (part, hit))
    # A jam here is the stuck-up failure: the switch would stay closed after the tongue drops.
    jam = _common(shapes["Ghost_arm"], shapes["Print_base"])
    report.append("rocked arm vs base overlap %.2f mm^3" % jam)
    if jam > 0.3:
        warnings.append("Rocked arm hits the base and can stick up (%.1f mm^3)." % jam)
    else:
        rocked_gap = _gap(shapes["Ghost_arm"], shapes["Print_base"])
        report.append("rocked arm gap %.2f mm" % rocked_gap)
        if rocked_gap < 0.10:
            warnings.append("Rocked arm nearly hits the base (gap %.2f mm)." % rocked_gap)
    # Same route as the yellow loops: half a turn on each neck, two straight
    # strands between them. Equal radii, so each straight run is the distance
    # between the spool centers and each wrap is a semicircle.
    rc = lay["peg_neck_r"] + lay["hook_band_tube"] + lay["peg_band_clear"]
    wrap = 2.0 * math.pi * rc
    y2, z2 = _rot_x(lay["band_arm_y"], lay["hook_z"], lay["hy"], lay["hz"], lay["spin"])
    rest_span = math.hypot(lay["band_arm_y"] - lay["band_base_y"], 0.0)
    up_span = math.hypot(y2 - lay["band_base_y"], z2 - lay["hook_z"])
    rest_path = 2.0 * rest_span + wrap
    up_path = 2.0 * up_span + wrap
    # Negative work means the band resists the lift. That is the return.
    rest_work = _band_work(lay["band_arm_y"], lay["hook_z"], lay["band_base_y"], lay["hook_z"], lay["hy"], lay["hz"])
    up_work = _band_work(y2, z2, lay["band_base_y"], lay["hook_z"], lay["hy"], lay["hz"])
    report.append(
        "band path %.0f mm at rest, %.0f mm when the feeler is held up"
        % (rest_path, up_path)
    )
    report.append("return moment at rest %.1f mm, at full lift %.1f mm" % (
        abs(rest_work) / max(rest_span, 1.0),
        abs(up_work) / max(up_span, 1.0),
    ))
    # A second band sits higher in the same groove, still under the cap.
    # One piled up on the cap is a different, bad, seat. This is the high one.
    z_hi = lay["hook_z"] + lay["hook_stack"]
    y2o, z2o = _rot_x(lay["band_arm_y"], z_hi, lay["hy"], lay["hz"], lay["spin"])
    out_work = _band_work(y2o, z2o, lay["band_base_y"], z_hi, lay["hy"], lay["hz"])
    out_span = math.hypot(y2o - lay["band_base_y"], z2o - z_hi)
    report.append("added band return moment at full lift %.1f mm" % (abs(out_work) / max(out_span, 1.0)))
    if rest_work >= 0.0 or up_work >= 0.0 or out_work >= 0.0:
        warnings.append("The rubber band pulls the feeler up instead of returning it.")
    if up_span < rest_span - 0.2:
        warnings.append("The rubber band goes slack when the feeler is lifted.")
    if rest_path < 120.0:
        warnings.append("The 2.25 in band would hang slack. The spools are too close.")
    # The rubber can fill the groove out to the flange, and the strands can be
    # as thick as a 1/2 in band folded into that groove. Neither may meet the strip.
    spring = shapes.get("Ref_spring")
    if spring is not None and spring.Volume > 0:
        # A pipe's plain BoundBox includes the sweep profile and reads about
        # 0.4 mm large. The optimal box is the tube: center at neck + tube +
        # clearance, outer face one tube radius past that.
        box = spring.optimalBoundingBox()
        report.append(
            "band solid %.0f mm^3   bbox x %.1f..%.1f  y %.1f..%.1f  z %.1f..%.1f"
            % (
                spring.Volume,
                box.XMin, box.XMax,
                box.YMin, box.YMax,
                box.ZMin, box.ZMax,
            )
        )
        for name in ("Print_arm", "Print_base", "Ref_ruler"):
            hit = _common(spring, shapes[name])
            if hit > 0.05:
                warnings.append("Rubber band intersects %s (%.2f mm^3)." % (name, hit))
    keep = _band_keepout(lay)
    gap = _gap(shapes["Ref_ruler"], keep)
    report.append("band keep-out to strip %.2f mm" % gap)
    if gap < 2.0:
        warnings.append("Rubber can reach the metal strip (clearance %.2f mm)." % gap)
    # Both strands run between the cheeks. Measure the yellow tube on each
    # straight run. The wraps stay in the grooves, and a stand-in box can
    # report a gap the solid does not have.
    def _strand_gap(side):
        piece = _band_strand(lay, side)
        if spring is not None and spring.Volume > 0:
            tube = lay["hook_band_tube"]
            rc = lay["peg_neck_r"] + tube + lay["peg_band_clear"]
            outer = lay["peg_x"] + side * (rc + tube)
            inner = lay["peg_x"] + side * (rc - tube)
            x0, x1 = (inner, outer) if inner < outer else (outer, inner)
            slab = _box(
                x0 - 0.30, -9.0, lay["peg_groove_z0"] - 0.2,
                x1 + 0.30, 9.0, lay["peg_groove_z1"] + 0.2,
            )
            cropped = spring.common(slab)
            if cropped.Volume > 0.01:
                piece = cropped
        return _gap(piece, shapes["Print_base"])

    hinge_gap = min(_strand_gap(1.0), _strand_gap(-1.0))
    report.append("band strands to base %.2f mm" % hinge_gap)
    if hinge_gap < 0.6:
        warnings.append("Rubber band meets the hinge (clearance %.2f mm)." % hinge_gap)
    _check_axle(shapes, lay, warnings, report)
    _check_relay(shapes, lay, warnings, report)
    _check_esp_clamp(shapes, lay, warnings, report)
    arm = shapes["Print_arm"]
    report.append("arm sole zmin %.3f" % arm.BoundBox.ZMin)
    if arm.BoundBox.ZMin < 4.75 or arm.BoundBox.ZMin > 4.85:
        warnings.append("Arm sole moved (zmin %.3f)." % arm.BoundBox.ZMin)
    # Arm peg is the same stack as the base peg: open groove, cone into one fence.
    z_join = lay["peg_groove_z1"] + lay["peg_flange_rise"]
    if not _solid_at(arm, lay["peg_x"] + lay["peg_flange_r"] - 0.30, lay["peg_arm_y"], z_join - 0.30):
        warnings.append("Arm peg cone does not meet the fence.")
    if _solid_at(arm, lay["peg_x"] + lay["peg_flange_r"] + 0.40, lay["peg_arm_y"], z_join - 0.30):
        warnings.append("Arm peg has a ledge under the fence.")
    if _solid_at(arm, lay["peg_x"] + lay["peg_neck_r"] + 1.30, lay["peg_arm_y"], lay["hook_z"]):
        warnings.append("Arm peg groove is filled.")
    if not _solid_at(arm, lay["peg_x"], lay["peg_arm_y"], lay["z_pad1"] - 0.40):
        warnings.append("Arm peg fence does not reach the holder.")
    if abs(arm.BoundBox.ZMax - lay["z_pad1"]) > 0.08:
        warnings.append("Arm top is not the holder plane (zmax %.2f)." % arm.BoundBox.ZMax)
    rail_x = (lay["pad_x0"] + lay["pad_x1"]) / 2.0
    rail_y = lay["pad_y1"] - 0.7
    if not _solid_at(arm, rail_x, rail_y, lay["z_pad1"] - 0.25):
        warnings.append("Arm top rail is missing.")
    if _solid_at(arm, rail_x, rail_y, lay["z_pad1"] + 0.35):
        warnings.append("Something stands proud of the arm top.")
    # Flat top of the fence. A spike above it is gone.
    z_fence = lay["peg_groove_z1"] + lay["peg_base_cap"]
    if not _solid_at(base, lay["peg_x"], lay["peg_base_y"], z_fence - 0.35):
        warnings.append("Base peg cap is missing.")
    if not _solid_at(base, lay["peg_x"] + lay["peg_flange_r"] - 0.35, lay["peg_base_y"], z_fence - 0.35):
        warnings.append("Base peg cap is not flat out to the fence.")
    if _solid_at(base, lay["peg_x"], lay["peg_base_y"], z_fence + 0.45):
        warnings.append("Base peg still has a spike.")
    # Fence bottom is the wide end of the flare. 2 mm below that.
    flare_z = lay["peg_groove_z1"] + lay["peg_flange_rise"] - 2.0
    drop = 2.0 / math.tan(math.radians(65.0))
    flare_r = lay["peg_flange_r"] - drop
    if not _solid_at(base, lay["peg_x"] + flare_r - 0.25, lay["peg_base_y"], flare_z):
        warnings.append("Base peg underside is still too shallow.")
    if _solid_at(base, lay["peg_x"] + flare_r + 0.45, lay["peg_base_y"], flare_z):
        warnings.append("Base peg underside is a ledge.")
    # Pegs are plain spools. A wall past the flange is the shield that was
    # on the wrong part. The catch is the knuckle, extended toward the gap.
    shield_x = lay["peg_x"] - lay["peg_flange_r"] - 0.40
    z_band = lay["hook_z"]
    for shape, y, label in (
        (base, lay["peg_base_y"], "Base"),
        (arm, lay["peg_arm_y"], "Arm"),
    ):
        if _solid_at(shape, shield_x, y, z_band):
            warnings.append("%s peg still has a gap-side shield." % label)
        if _solid_at(shape, lay["peg_x"] - (lay["peg_neck_r"] + 1.15), y, z_band):
            warnings.append("%s peg groove is filled." % label)
    z_cap = lay["peg_groove_z1"] + lay["peg_base_cap"]
    if _solid_at(base, shield_x, lay["peg_base_y"], z_cap - 0.30):
        warnings.append("Base peg shield still reaches the cap.")
    if _solid_at(arm, shield_x, lay["peg_arm_y"], lay["z_pad1"] - 1.70):
        warnings.append("Arm peg shield still reaches the holder.")
    end_x = lay.get("hinge_end_x")
    if end_x is None:
        warnings.append("Gap hinge cylinder was not extended.")
    else:
        report.append("hinge cylinder end x %.2f" % end_x)
        hy = lay["hy"]
        hz = lay["hz"]
        mid = (end_x + lay["base_a0"]) * 0.5
        if not _solid_at(base, mid, hy, hz):
            warnings.append("Gap hinge cylinder does not reach x %.2f." % end_x)
        if not _solid_at(base, end_x + 0.15, hy, hz):
            warnings.append("Gap hinge cylinder stops short of x %.2f." % end_x)
        if _solid_at(base, end_x - 0.20, hy, hz):
            warnings.append("Gap hinge cylinder sticks out past x %.2f." % end_x)
        if _solid_at(base, mid, hy + lay["knuckle_r"] + 0.40, hz):
            warnings.append("The old hinge lip is still on the holder.")
        # Above the sleeper and below the cylinder, so only the tall web is here.
        if not _solid_at(base, -0.40, hy, 8.0):
            warnings.append("Gap hinge buttress is missing.")
        if not _solid_at(base, -0.40, hy, 10.3):
            warnings.append("Gap hinge buttress does not meet the cylinder.")
        if not _solid_at(base, 1.45, hy, 4.0):
            warnings.append("Gap hinge buttress does not tie into the plinth.")
        if _solid_at(base, 1.45, hy, 7.2):
            warnings.append("Gap hinge buttress rises into the band.")
        br = lay.get("hinge_buttress_r") or 0.0
        ye = lay.get("hinge_buttress_y") or 0.0
        if br < 0.6 or ye < 1.0:
            warnings.append("Gap hinge buttress edges are still sharp.")
        else:
            report.append("buttress inside edge r %.2f" % br)
            c45 = math.cos(math.pi / 4.0)
            for sign in (1.0, -1.0):
                # Old knife edge of the face toward the rubber.
                if _solid_at(base, 0.0, hy + sign * ye, 8.0):
                    warnings.append("Gap hinge buttress inside edge is still sharp.")
                ax = -br
                ay = hy + sign * (ye - br)
                if not _solid_at(base, ax + 0.65 * c45, ay + sign * 0.65 * c45, 8.0):
                    warnings.append("Gap hinge buttress inside round cut through the web.")
                if _solid_at(base, ax + 1.25 * c45, ay + sign * 1.25 * c45, 8.0):
                    warnings.append("Gap hinge buttress inside edge was not rounded.")
                # Old knife edge on the exposed sleeper top, before the plinth.
                if _solid_at(base, 0.80, hy + sign * ye, 5.50):
                    warnings.append("Gap hinge buttress top edge is still sharp.")
                sy = hy + sign * (ye - br)
                sz = 5.50 - br
                if not _solid_at(base, 0.80, sy + sign * 0.65 * c45, sz + 0.65 * c45):
                    warnings.append("Gap hinge buttress top round cut through the sleeper.")
                if _solid_at(base, 0.80, sy + sign * 1.25 * c45, sz + 1.25 * c45):
                    warnings.append("Gap hinge buttress top edge was not rounded.")
            # The round stops before the plinth. A groove there is a cut that went too far.
            if not _solid_at(base, lay["base_a0"] + 0.20, hy + ye - 0.20, lay["plinth_z1"] - 0.30):
                warnings.append("Gap hinge buttress round cut into the plinth.")
    return report, warnings


def _solid_at(shape, x, y, z):
    try:
        return bool(shape.isInside(_v(x, y, z), 0.02, True))
    except Exception:
        return False


def _check_axle(shapes, lay, warnings, report):
    """Gap end is a wall. Glass end is an open pocket. Bores are teardrops."""
    base = shapes["Print_base"]
    arm = shapes["Print_arm"]
    hy, hz = lay["hy"], lay["hz"]
    wall_x = lay["base_a0"] + 1.1
    bore_x = (lay["axle_x0"] + lay["base_a1"]) / 2.0
    seat = lay["base_a1"] - lay["axle_x0"]
    if not _solid_at(base, wall_x, hy, hz):
        warnings.append("Gap end of the pivot is open. The filament can walk out.")
    if not _solid_at(base, lay["axle_x0"] - 0.15, hy, hz):
        warnings.append("Gap filament seat cuts through the end wall.")
    if _solid_at(base, lay["axle_x0"] + 0.25, hy, hz):
        warnings.append("Gap filament seat is still too shallow.")
    if seat < 1.6:
        warnings.append("Gap filament seat is only %.2f mm deep." % seat)
    if _solid_at(base, bore_x, hy, hz):
        warnings.append("Pivot bore is filled.")
    # Teardrop point is open. A flat roof there prints small and the pin will not feed.
    bore_r = lay["bore_r"]
    apex_z = hz + bore_r * 2.55 - 0.20
    if _solid_at(base, bore_x, hy, apex_z):
        warnings.append("Pivot hole has no teardrop.")
    if _solid_at(base, bore_x, hy + bore_r - 0.12, hz):
        warnings.append("Pivot bore is too tight to feed the filament.")
    arm_x = (lay["arm_x0"] + lay["arm_x1"]) / 2.0
    arm_r = lay["arm_bore_r"]
    # The arm teardrop points toward the door, below the pin.
    arm_apex = hz - (arm_r * 2.55 - 0.20)
    if _solid_at(arm, arm_x, hy, arm_apex):
        warnings.append("Arm pivot hole has no teardrop.")
    if _solid_at(arm, arm_x, hy + arm_r - 0.12, hz):
        warnings.append("Arm bore is too tight to feed the filament.")
    # Pocket, open on top, end wall and side walls kept. Mouth bottom is cut.
    pocket_x = (lay["base_b1"] + lay["axle_pocket_x"]) / 2.0
    # Near the bore the pocket is open. Toward the glass the floor rises.
    x_open = lay["base_b1"] + 0.9
    if _solid_at(base, x_open, hy, hz - 0.15):
        warnings.append("Filament pocket is filled.")
    if _solid_at(base, x_open, hy, hz + 1.2):
        warnings.append("Filament pocket does not open upward.")
    _x_ramp, z_floor, x_lip, z_out = _filament_ramp_ends(lay)
    # The horn used to plug the cheek bore. The ramp has to leave that hole.
    if _solid_at(base, lay["base_b1"] - 0.45, hy, hz):
        warnings.append("Filament ramp does not leave the bore.")
    if not _solid_at(base, lay["base_b1"] - 0.45, hy, z_floor - 0.35):
        warnings.append("Filament ramp cuts below the bore.")
    if not _solid_at(base, x_lip - 0.15, hy, hz + 0.20):
        warnings.append("Filament ramp does not lift the pin out.")
    if not _solid_at(base, lay["axle_pocket_x"] + 0.9, hy, hz):
        warnings.append("Filament pocket has no end wall.")
    # The old exit cut a groove under the lip. That span stays solid.
    if not _solid_at(base, x_lip + 0.45, hy, z_out - 0.12):
        warnings.append("Filament exit cuts a gap in the pocket.")
    # Pocket walls are the flat horn top. A round port or a block sticks up.
    horn_top = hz + lay["filament_r"]
    horn_end = lay["axle_pocket_x"] + 1.8
    x_wall = horn_end - 0.50
    if not _solid_at(base, x_wall, hy, horn_top - 0.20):
        warnings.append("Filament pocket wall is missing.")
    if not _solid_at(base, x_wall, hy + 1.8, horn_top - 0.20):
        warnings.append("Filament pocket wall is missing.")
    if _solid_at(base, x_wall, hy, horn_top + 0.45):
        warnings.append("Filament pocket wall is not flat.")
    if _solid_at(base, x_wall, hy + 1.8, horn_top + 0.45):
        warnings.append("Filament pocket wall is not flat.")
    if not _solid_at(base, pocket_x, hy - 2.2, hz):
        warnings.append("Filament pocket has no side wall.")
    if not _solid_at(base, pocket_x, hy, 1.2):
        warnings.append("Filament wedge cuts through the plate.")
    # The mouth used to keep going under the filament. The floor stops on it.
    if not _solid_at(base, lay["axle_pocket_x"] - 1.2, hy, hz - lay["filament_r"] - 0.45):
        warnings.append("Filament pocket is deeper than the filament.")
    # The walls used to keep going above the filament.
    if not _solid_at(base, pocket_x, hy - 2.2, hz + lay["filament_r"] - 0.30):
        warnings.append("Filament pocket wall stops short of the filament.")
    if _solid_at(base, pocket_x, hy - 2.2, hz + lay["filament_r"] + 0.45):
        warnings.append("Filament pocket is taller than the filament.")
    # Left slit stays a square tunnel. Glass end is one curved slope.
    slot_z = (lay["slot_z0"] + lay["slot_z1"]) / 2.0
    if _solid_at(arm, lay["pad_x0"] + 1.2, hy, slot_z):
        warnings.append("Strip slot is closed.")
    if not _solid_at(arm, lay["pad_x0"] + 1.2, hy, lay["z_pad1"] - 0.35):
        warnings.append("Gap slit roof is open.")
    if not _solid_at(arm, lay["pad_x1"] - 5.4 - 0.25, hy, lay["z_pad0"] + 1.2):
        warnings.append("Locking notch lip is missing.")
    # Left of the notch. The notch itself is an opening, not a missing floor.
    # The exit ramp used to open through, past the strip and out to the rails.
    x_exit = lay["pad_x1"] + 0.45
    x_arc = lay["pad_x0"] + 0.50
    s_exit = max(-1.0, min(1.0, (x_exit - x_arc) / FEELER_R))
    z_exit = lay["z_slot"] + FEELER_R * (1.0 - math.sqrt(max(0.0, 1.0 - s_exit * s_exit)))
    if not _solid_at(arm, x_exit, hy, z_exit - 0.20):
        warnings.append("Exit ramp has a slit through the floor.")
    if not _solid_at(arm, x_exit, hy + lay["half_w"] + 0.55, z_exit - 0.20):
        warnings.append("Exit ramp slit runs past the strip.")
    if _solid_at(arm, x_exit, hy, z_exit + 0.55):
        warnings.append("Exit ramp closed the strip.")
    if _solid_at(base, lay["base_a0"] + 0.8, hy, lay["hz"] + lay["knuckle_r"] + 1.3):
        warnings.append("Gap cheek still blocks the feeler curve.")
    hold = _gap_holder_bounds(lay)
    tube = lay["hook_band_tube"]
    rc = lay["peg_neck_r"] + tube + lay["peg_band_clear"]
    strand_x = lay["peg_x"] - rc
    # The old tunnel. The strand is in the open, against a flat face.
    if _solid_at(base, strand_x, hy, hold["shelf_z0"] + 0.15):
        warnings.append("Gap hinge shelf is back over the strand.")
    if _solid_at(base, strand_x, hy, lay["hook_z"]):
        warnings.append("Gap holder crosses the rubber strand.")
    if _solid_at(base, strand_x, hy, hold["foot_z1"] - 0.25):
        warnings.append("Gap hinge foot is back under the strand.")
    tie_x = (hold["tie_x0"] + hold["tie_x1"]) / 2.0
    if _solid_at(base, tie_x, hy, lay["hook_z"]):
        warnings.append("Gap hinge wall is back beside the strand.")
    x_face = hold["x_post"]
    face_r = hold["edge_r"]
    z_face = hold["z_face"]
    # Middle of the face, on the flat, in the plastic.
    if not _solid_at(base, x_face + 0.25, hy, lay["hook_z"]):
        warnings.append("Gap band face is missing.")
    if not _solid_at(base, x_face + 0.25, hy + 3.0, lay["hook_z"]):
        warnings.append("Gap band face is not flat along the band.")
    if _solid_at(base, x_face - 0.20, hy, lay["hook_z"]):
        warnings.append("Gap band face bulges into the rubber.")
    # Sharp corner of the +Y end, outside the quarter-round.
    y_end = hy + hold["y"]
    if _solid_at(base, x_face + 0.20, y_end - 0.20, lay["hook_z"]):
        warnings.append("Gap band face still has a sharp end.")
    # Inside the quarter-round and outside the chord, so a flat chamfer fails.
    if not _solid_at(base, x_face + 0.35, y_end - 0.35, lay["hook_z"]):
        warnings.append("Gap band face end is not a round.")
    if not _solid_at(base, lay["base_a1"] - 0.20, y_end - 0.30, lay["hook_z"]):
        warnings.append("Gap band face round breaks through the post.")
    # Top edge, out where the knuckle does not cover the post.
    if _solid_at(base, x_face + 0.20, hy + 5.2, z_face - 0.20):
        warnings.append("Gap band face still has a sharp top edge.")
    if not _solid_at(base, x_face + 0.35, hy + 4.5, z_face - 0.35):
        warnings.append("Gap band face top is not a round.")
    if not _solid_at(base, x_face + 0.35, hy + 5.0, z_face - 0.80):
        warnings.append("Gap band face round ate the post.")
    # Where the top round meets the end round. Two cylinders cross at
    # about 1.22 mm and leave a ridge. The ball is 1.0 mm.
    diag = 1.15 / math.sqrt(3.0)
    for y_sign in (1.0, -1.0):
        y_edge = hy + y_sign * hold["y"]
        cy = y_edge - y_sign * face_r
        ridge = (
            x_face + face_r - diag,
            cy + y_sign * diag,
            z_face - face_r + diag,
        )
        if _solid_at(base, ridge[0], ridge[1], ridge[2]):
            warnings.append("Gap band face corner is still a ridge.")
        keep = 0.70 / math.sqrt(3.0)
        if not _solid_at(
            base,
            x_face + face_r - keep,
            cy + y_sign * keep,
            z_face - face_r + keep,
        ):
            warnings.append("Gap band face corner round ate the post.")
    neck = lay["base_a1"] - x_face
    glass_r = hold["glass_r"]
    x_glass = lay["base_a1"]
    # Top of the end, beside the dome. A square lip here is the frame.
    x_mid = x_face + 0.70
    for y_sign in (1.0, -1.0):
        ye = hy + y_sign * hold["y"]
        if _solid_at(base, x_mid, ye - y_sign * 0.12, z_face - 0.12):
            warnings.append("Gap post end still has a sharp top edge.")
        if not _solid_at(base, x_mid, ye - y_sign * 0.45, z_face - 0.45):
            warnings.append("Gap post end top is not a round.")
        # Glass vertical corner, down at the band, clear of the top round.
        if _solid_at(base, x_glass - 0.08, ye - y_sign * 0.08, lay["hook_z"]):
            warnings.append("Gap post end still has a sharp glass corner.")
        if not _solid_at(base, x_glass - 0.28, ye - y_sign * 0.28, lay["hook_z"]):
            warnings.append("Gap post glass corner is not a round.")
        if not _solid_at(base, x_glass - 0.15, ye - y_sign * 0.15, lay["plinth_z1"] - 0.15):
            warnings.append("Gap post round cut a ledge into the plinth.")
        # The overlap slab used to refill a square lip under the dome.
        if _solid_at(base, x_face + 0.15, ye - y_sign * 0.30, z_face - face_r - 0.06):
            warnings.append("Gap band corner still has a square lip.")
        # The glass-corner slabs used to leave a block outside that round.
        if _solid_at(base, x_glass - 0.07, ye - y_sign * 0.08, z_face - 0.55):
            warnings.append("Gap post glass corner still has a square block.")
    report.append(
        "gap band face x %.2f, neck %.2f mm, edge radius %.2f mm, end radius %.2f mm"
        % (x_face, neck, face_r, glass_r)
    )
    if neck < 1.2:
        warnings.append("Gap hinge holder is still under 1.2 mm thick (%.2f mm)." % neck)
    if _solid_at(arm, lay["pad_x1"] - 0.45, hy, lay["z_pad1"] - 0.40):
        warnings.append("Glass end of the strip slot does not open toward the user.")
    # The old second pocket was a hole past the wedge. The floor stays.
    if not _solid_at(arm, lay["pad_x1"] - 0.45, hy, lay["z_slot"] - 0.55):
        warnings.append("Glass end has a second pocket under the slope.")
    # Under the bend. The old check sat on the short scoop.
    x_curve = lay["pad_x0"] + 0.50
    if not _solid_at(arm, x_curve + 2.0, hy, lay["z_slot"] - 0.45):
        warnings.append("Strip bend has no floor.")
    if _solid_at(arm, x_curve + 4.0, hy, lay["z_slot"] + 0.70):
        warnings.append("Strip bend is closed.")
    report.append(
        "gap filament seat %.2f mm deep, end wall %.2f mm at x %.2f"
        % (lay["base_a1"] - lay["axle_x0"], lay["axle_wall"], lay["axle_x0"])
    )
    report.append(
        "axle wall at x %.1f, filament scoop meets the bore by x %.1f"
        % (lay["axle_x0"], lay["base_b1"])
    )


def _check_relay(shapes, lay, warnings, report):
    pcb = shapes.get("Ref_relay")
    body = shapes.get("Ref_relay_body")
    term = shapes.get("Ref_relay_term")
    clamp = shapes.get("Print_relay_clamp")
    base = shapes["Print_base"]
    if pcb is None or clamp is None:
        warnings.append("Relay cradle is missing.")
        return
    for name, shape in (
        ("relay board", pcb),
        ("relay body", body),
        ("relay terminals", term),
    ):
        if shape is None:
            continue
        hit = _common(shape, base)
        if hit > 0.5:
            warnings.append("Relay cradle cuts the %s (%.1f mm^3)." % (name, hit))
        hit = _common(shape, clamp)
        if hit > 0.5:
            warnings.append("Relay clamp cuts the %s (%.1f mm^3)." % (name, hit))
    hit = _common(clamp, base)
    if hit > 0.5:
        warnings.append("Relay clamp intersects the base (%.1f mm^3)." % hit)
    for name in ("Print_arm", "Ghost_arm", "Ref_switch", "Ref_lever", "Ref_spring"):
        shape = shapes.get(name)
        if shape is None:
            continue
        hit = _common(body if body is not None else pcb, shape)
        if hit > 0.5:
            warnings.append("Relay hits %s (%.1f mm^3)." % (name, hit))
    report.append(
        "relay board x %.1f..%.1f  y %.1f..%.1f"
        % (lay["relay_x0"], lay["relay_x1"], lay["relay_y0"], lay["relay_y1"])
    )
    # Insert hole, not a tap and not a clearance hole. Floor stays in the plate.
    rx, ry = lay["relay_clamp_x"], lay["relay_clamp_y"]
    mouth = lay["relay_boss_z"]
    mid_z = mouth - INSERT_RELAY_DEPTH * 0.5
    if _solid_at(base, rx, ry, mid_z):
        warnings.append("Relay insert hole is missing.")
    if _solid_at(base, rx + 1.85, ry, mid_z):
        warnings.append("Relay insert hole is still a screw clearance hole.")
    if not _solid_at(base, rx + 2.40, ry, mid_z):
        warnings.append("Relay insert hole is too big for the boss.")
    if not _solid_at(base, rx, ry, 0.40):
        warnings.append("Relay insert hole goes through the plate.")
    report.append("relay insert mid z %.2f" % mid_z)
    _check_button_hole(
        clamp, rx, ry, lay["relay_seat_z"], lay["relay_clamp_z1"], warnings, "Relay",
    )
    _check_clamp_neck(clamp, _relay_clamp_plan(lay), lay["relay_seat_z"], warnings, "Relay")
    # Leads under the can. The corner posts stay, the middle stays open.
    leads = _box(
        lay["relay_x0"] + 14.0, lay["relay_y0"] + 5.5, lay["relay_pcb_z0"] - 3.4,
        lay["relay_x0"] + 38.0, lay["relay_y1"] - 5.5, lay["relay_pcb_z0"] - 0.45,
    )
    hit = _common(leads, base)
    if hit > 0.5:
        warnings.append("Relay leads have no clearance under the can (%.1f mm^3)." % hit)
    post = (
        lay["relay_x0"] + 2.4,
        lay["relay_y0"] + 2.2,
        (lay["pz"] + lay["relay_pcb_z0"]) / 2.0,
    )
    if not _solid_at(base, *post):
        warnings.append("Relay corner post is missing.")
    # Gap-end input pins stay open. The corner stops are not this box.
    pins = _box(
        lay["relay_x0"] - 0.4, (lay["relay_y0"] + lay["relay_y1"]) / 2.0 - 4.0,
        lay["relay_pcb_z1"] + 0.2,
        lay["relay_x0"] + 8.0, (lay["relay_y0"] + lay["relay_y1"]) / 2.0 + 4.0,
        lay["relay_pcb_z1"] + 8.0,
    )
    hit = _common(pins, base)
    if hit > 0.5:
        warnings.append("Relay input pins are covered (%.1f mm^3)." % hit)
    report.append("relay lead clearance %.1f mm" % (lay["relay_pcb_z0"] - lay["pz"]))
    bearing = lay["relay_clamp_z1"] - CLAMP_SEAT_DEPTH
    tip = bearing - 6.0
    floor = mouth - INSERT_RELAY_DEPTH
    brass_top = floor + INSERT_LEN_MM
    report.append(
        "relay screw M3x6 tip z %.2f, %.2f mm into the brass, brass top %.2f mm below the boss"
        % (tip, brass_top - tip, mouth - brass_top)
    )
    if tip < floor + 0.40:
        warnings.append("Relay screw bottoms in the boss (%.2f mm spare)." % (tip - floor))
    if brass_top - tip < 1.0:
        warnings.append(
            "Relay screw does not reach the lowered insert (%.2f mm into the brass)."
            % (brass_top - tip)
        )
    if mouth - brass_top < 0.8:
        warnings.append("Relay insert is still at the top of the tower.")
    if lay["relay_boss_z"] > lay["relay_pcb_z1"] - 0.70:
        warnings.append("Relay clamp tower is too tall to press the board.")
    if _solid_at(base, rx, ry, lay["relay_pcb_z1"] - 0.30):
        warnings.append("Relay clamp tower still reaches the board.")
    # High/low jumper is above the bar. The bar is full width on the gap half.
    report.append(
        "relay clamp x %.1f on the lower edge, board center %.1f"
        % (lay["relay_clamp_x"], (lay["relay_x0"] + lay["relay_x1"]) / 2.0)
    )
    if _common(_relay_jumper_box(lay), clamp) > 0.5:
        warnings.append("Relay clamp runs into the high/low jumper.")


def _check_button_hole(shape, x, y, z0, z1, warnings, label):
    """Shank is M3 clearance. The top pocket matches the button head."""
    mid = (z0 + (z1 - CLAMP_SEAT_DEPTH)) / 2.0
    seat_z = z1 - 0.45
    if _solid_at(shape, x, y, mid):
        warnings.append("%s clamp hole is missing." % label)
    if not _solid_at(shape, x + 2.05, y, mid):
        warnings.append("%s clamp hole is still an insert hole." % label)
    if _solid_at(shape, x + 1.45, y, mid):
        warnings.append("%s clamp hole is tight on the screw." % label)
    if _solid_at(shape, x + 2.90, y, seat_z):
        warnings.append("%s clamp has no button-head seat." % label)
    if not _solid_at(shape, x + 3.55, y, seat_z):
        warnings.append("%s clamp seat cuts through the collar." % label)


def _check_clamp_neck(shape, plan, z0, warnings, label):
    """The collar meets the bar on a fillet, and the bar corners are round."""
    if "probe_solid" not in plan:
        _lobe_edges(plan)
    z = z0 + CLAMP_THICK_MM * 0.5
    sx, sy = plan["probe_solid"]
    ax, ay = plan["probe_air"]
    cx, cy = plan["probe_corner_air"]
    if not _solid_at(shape, sx, sy, z):
        warnings.append("%s clamp fillet is missing." % label)
    if _solid_at(shape, ax, ay, z):
        warnings.append("%s clamp fillet is still a sharp corner." % label)
    if _solid_at(shape, cx, cy, z):
        warnings.append("%s clamp bar still has a sharp corner." % label)


def _check_esp_clamp(shapes, lay, warnings, report):
    clamp = shapes.get("Print_esp_clamp")
    base = shapes["Print_base"]
    if clamp is None:
        warnings.append("ESP clamp is missing.")
        return
    ecx, ecy = lay["clamp_x"], lay["clamp_y"]
    z0 = lay["clamp_seat_z"]
    _check_button_hole(clamp, ecx, ecy, z0, lay["clamp_z1"], warnings, "ESP")
    _check_clamp_neck(clamp, _esp_clamp_plan(lay), z0, warnings, "ESP")
    x0, y0 = lay["esp_x0"], lay["esp_y0"]
    y1 = lay["esp_y1"]
    z_board = lay["esp_pcb_z1"]
    # The tongue has to land on the bare corner, and only there.
    bite = _box(x0 + 0.4, y0 + 4.3, z_board + 0.05, x0 + 5.2, y0 + 6.1, z_board + 2.2)
    if _common(bite, clamp) < 1.0:
        warnings.append("ESP clamp does not hold the USB corner.")
    for name in ("Ref_usb", "Ref_esp_can"):
        other = shapes.get(name)
        if other is None:
            continue
        hit = _common(other, clamp)
        if hit > 0.5:
            warnings.append("ESP clamp cuts %s (%.1f mm^3)." % (name, hit))
        hit = _common(other, base)
        if hit > 0.5:
            warnings.append("ESP cradle cuts %s (%.1f mm^3)." % (name, hit))
    pcb = shapes.get("Ref_esp")
    if pcb is not None:
        hit = _common(pcb, base)
        if hit > 0.5:
            warnings.append("ESP cradle cuts the board (%.1f mm^3)." % hit)
        hit = _common(pcb, clamp)
        outside = hit - _common(bite, clamp)
        # The clamp may cross the board only inside the corner bite.
        if outside > 1.0:
            warnings.append("ESP clamp covers the board past the USB corner.")
    for label, blocks in (
        ("pin header", _esp_pin_keepouts(lay)),
        ("header solder", _esp_solder_keepouts(lay)),
    ):
        for block in blocks:
            hit = _common(block, base)
            if hit > 0.4:
                warnings.append("ESP %s is blocked by the cradle (%.1f mm^3)." % (label, hit))
                break
            hit = _common(block, clamp)
            if hit > 0.4:
                warnings.append("ESP %s is blocked by the clamp (%.1f mm^3)." % (label, hit))
                break
    if _common(clamp, base) > 0.5:
        warnings.append("ESP clamp intersects the base (%.1f mm^3)." % _common(clamp, base))
    usb_y = (y0 + y1) / 2.0
    if not _solid_at(base, x0 - 5.0, usb_y, 0.45):
        warnings.append("ESP cable pocket cuts through the back.")
    if _solid_at(base, x0 - 5.0, usb_y, 2.4):
        warnings.append("ESP cable pocket is missing.")
    spool_clear = (lay["peg_base_y"] - lay["peg_flange_r"]) - lay["port_y1"]
    bay_len = x0 - lay["port_x0"]
    report.append(
        "esp plug bay %.0f mm long, y %.1f..%.1f, %.1f mm below the spool"
        % (bay_len, lay["port_y0"], lay["port_y1"], spool_clear)
    )
    if spool_clear < 4.0:
        warnings.append("ESP plug bay is too close to the spool (%.1f mm)." % spool_clear)
    if bay_len < 18.0:
        warnings.append("ESP plug bay is too short for a large power plug (%.0f mm)." % bay_len)
    cable = _esp_cable(lay)
    hit = _common(cable, base)
    if hit > 0.4:
        warnings.append("ESP power cable or port is blocked (%.1f mm^3)." % hit)
    hit = _common(cable, clamp)
    if hit > 0.4:
        warnings.append("ESP clamp blocks the power cable (%.1f mm^3)." % hit)
    spring = shapes.get("Ref_spring")
    if spring is not None and _common(cable, spring) > 0.4:
        warnings.append("ESP power cable hits a rubber band.")
    # Open above the board. The old lips sat here and the board could not drop in.
    if _solid_at(base, x0 + 4.5, y0 + 2.0, z_board + 0.70):
        warnings.append("ESP mount still overhangs the lower USB corner.")
    if _solid_at(base, x0 + 4.5, y1 - 4.0, z_board + 0.70):
        warnings.append("ESP mount still overhangs the upper USB corner.")
    x1 = lay["esp_x1"]
    x_blank = x1 - 5.6
    xa = (x_blank + x1) / 2.0
    if not _solid_at(base, xa, y0 - 1.0, z_board):
        warnings.append("ESP antenna corner stop is missing on the lower edge.")
    if not _solid_at(base, xa, y1 + 1.0, z_board):
        warnings.append("ESP antenna corner stop is missing on the upper edge.")
    if not _solid_at(base, x1 + 0.8, y0 + 1.5, z_board):
        warnings.append("ESP antenna end stop is missing.")
    if _solid_at(base, x1 + 0.6, (y0 + y1) / 2.0, z_board + 0.4):
        warnings.append("ESP antenna end is blocked.")
    mx = (lay["relay_x0"] + lay["relay_x1"]) / 2.0
    my = (lay["relay_y0"] + lay["relay_y1"]) / 2.0
    skin = lay["plate_skin"]
    if not _solid_at(base, mx, my, 0.40):
        warnings.append("Base plate skin is missing.")
    if not _solid_at(base, mx, my, skin - 0.25):
        warnings.append("Base plate skin is thinner than %.2f mm." % skin)
    if _solid_at(base, mx, my, skin + 0.35):
        warnings.append("Base plate is thicker than the %.2f mm skin." % skin)
    report.append("plate skin %.2f mm" % skin)
    if lay["esp_boss_z"] > lay["esp_pcb_z1"] - 0.70:
        warnings.append("ESP clamp tower is too tall to press the board.")
    if _solid_at(base, ecx, ecy, lay["esp_pcb_z1"] - 0.30):
        warnings.append("ESP clamp tower still reaches the board.")
    if not _solid_at(base, ecx, ecy, 0.40):
        warnings.append("ESP insert hole goes through the plate.")
    if not _solid_at(base, x0 + 1.6, y0 - 1.0, z_board):
        warnings.append("ESP lower fence is missing.")
    stile = lay["stile_w"]
    if _solid_at(base, stile - 2.9, y1 - 1.2, z_board + 4.0):
        warnings.append("ESP cradle fills the pin row.")
    if _solid_at(base, stile - 7.0, y1 - 1.2, z_board + 9.4):
        warnings.append("ESP cradle covers the middle of the pin row.")
    if not _solid_at(base, (x0 + stile) / 2.0, (y0 + y1) / 2.0, lay["esp_pcb_z0"] - 0.4):
        warnings.append("ESP center shelf is missing.")
    bearing = lay["clamp_z1"] - CLAMP_SEAT_DEPTH
    tip = bearing - 8.0
    floor = lay["esp_boss_z"] - INSERT_ESP_DEPTH
    brass = lay["esp_boss_z"] - INSERT_LEN_MM
    report.append("esp screw M3x8 tip z %.2f, spare above the floor %.2f" % (tip, tip - floor))
    report.append(
        "esp standoff %.1f mm, relay lead gap %.1f mm"
        % (lay["esp_pcb_z0"] - lay["pz"], lay["relay_pcb_z0"] - lay["pz"])
    )
    if tip < floor + 0.40:
        warnings.append("ESP screw bottoms in the boss (%.2f mm spare)." % (tip - floor))
    # The tower is 1 mm below the board, so the M3x8 no longer sticks
    # a full millimetre past the brass. It still has to come out the bottom.
    if tip > brass - 0.15:
        warnings.append("ESP screw does not reach through the insert.")


def _band_strand(lay, side):
    """Straight run of the reference band. side +1 is toward the hinge, -1 toward the gap.

    Same radius as the yellow loops: center at neck + tube + band clearance,
    outer face one tube radius past that. A box that starts at the neck
    ignores that clearance and reports a gap the rubber does not have.
    """
    tube = lay["hook_band_tube"]
    rc = lay["peg_neck_r"] + tube + lay["peg_band_clear"]
    outer = lay["peg_x"] + side * (rc + tube)
    inner = lay["peg_x"] + side * (rc - tube)
    x0, x1 = (inner, outer) if side > 0 else (outer, inner)
    z0 = lay["peg_groove_z0"] + 0.25
    z1 = lay["peg_groove_z1"] - 0.25
    # Only the run across the knuckle. At the spool the strand is in the groove.
    return _box(x0, -9.0, z0, x1, 9.0, z1)


def _band_keepout(lay):
    """Everywhere a band in the grooves can sit, including a thick strand.

    The flanges stop the rubber at the spool. Between the spools the strand
    is the straight tangent, plus the thickness of the rubber.
    """
    x = lay["peg_x"]
    tube = lay["hook_band_tube"]
    rc = lay["peg_neck_r"] + tube + lay["peg_band_clear"]
    z0 = lay["peg_groove_z0"] + 0.2
    z1 = lay["peg_groove_z1"] - 0.2
    ya = lay["peg_arm_y"]
    yb = lay["peg_base_y"]
    parts = []
    for y in (ya, yb):
        parts.append(_cyl_z(x, y, z0, z1, lay["peg_flange_r"] - 0.15))
    # Same station as the yellow loops, not a box that starts on the neck.
    parts.append(_box(x - (rc + tube), yb, z0, x - (rc - tube), ya, z1))
    parts.append(_box(x + (rc - tube), yb, z0, x + (rc + tube), ya, z1))
    return Part.Compound(parts)


def _add(doc, name, shape, color, trans=0, group=None):
    obj = doc.addObject("Part::Feature", name)
    obj.Shape = shape
    if group is not None:
        group.addObject(obj)
    if FreeCADGui is not None and App.GuiUp:
        obj.ViewObject.ShapeColor = color
        obj.ViewObject.Transparency = trans
    return obj


def _clear_geometry(doc):
    for _ in range(6):
        victims = [obj.Name for obj in doc.Objects if obj.TypeId != "Spreadsheet::Sheet"]
        if not victims:
            return
        for name in victims:
            try:
                doc.removeObject(name)
            except Exception:
                pass


def _cell_has_alias(sheet, alias):
    try:
        raw = sheet.get(alias)
    except Exception:
        return False
    return raw not in (None, "")


def _write_sheet_params(sheet, values, overwrite):
    sheet.set("A1", "Receiving-leaf limit switch")
    sheet.set("A2", "Edit column C only. Then run RebuildSynergyDoor. The solids rebuild from these cells.")
    sheet.set("A3", "MEASURED is a caliper reading. GUESS still needs a caliper. CHOICE is a knob you can leave.")
    sheet.mergeCells("A2:F2")
    sheet.mergeCells("A3:F3")
    for col, text in enumerate(("Group", "Name", "Value", "Unit", "Status", "What it does"), start=1):
        sheet.set("%s5" % chr(64 + col), text)
    kept = {}
    for i, (alias, _d, _u, _g, _s, _desc) in enumerate(PARAMS):
        try:
            text = str(sheet.get("E%d" % (6 + i)) or "").strip()
        except Exception:
            text = ""
        if text:
            kept[alias] = text
    for row in range(6, 6 + len(PARAMS) + 8):
        for col in "ABCDEF":
            try:
                sheet.set("%s%d" % (col, row), "")
            except Exception:
                pass
    for i, (alias, default, unit, group, status, desc) in enumerate(PARAMS):
        row = 6 + i
        sheet.set("A%d" % row, group)
        sheet.set("B%d" % row, alias)
        cell = "C%d" % row
        if overwrite or not _cell_has_alias(sheet, alias):
            value = values.get(alias, default)
            sheet.set(cell, repr(value) if isinstance(value, str) else ("%s" % value))
        sheet.set("D%d" % row, unit)
        sheet.set("E%d" % row, kept.get(alias, status))
        sheet.set("F%d" % row, desc)
        try:
            sheet.setAlias(cell, alias)
        except Exception:
            pass


def read_params(sheet):
    values = default_params()
    for alias, _d, _u, _g, _s, _desc in PARAMS:
        try:
            raw = sheet.get(alias)
        except Exception:
            continue
        if raw in (None, ""):
            continue
        values[alias] = _qty(raw)
    return values


def _write_results(sheet, p, lay, warnings, report):
    lines = []
    lines.append("Rebuild wrote this sheet. Change Parameters, then run the macro again.")
    lines.append(
        "The plate sticks to the OUTSIDE face of the receiving leaf. The bent strip hangs in the gap. The pocket stays empty."
    )
    lines.append(
        "The pin runs left to right. Facing the door, the arm rocks up and down. It does not sweep across the face."
    )
    lines.append(
        "The door tongue rises about %.0f mm. That lifts the strip about %.1f mm, then the tongue holds it up until the tongue drops."
        % (p["tongue_travel_mm"], lay["tip_rise"])
    )
    lines.append(
        "Switch is the eBay V-153-1C25. It stands above the pivot. The lever is straight, and it leaves the hinge toward the door instead of running flat along the plate, so the tip stays above the plate. The body sits out at that hinge. The blade is shifted past the glass cheek. A finger on the barrel pushes the lever outward about 12 mm down from the hinge. The two mounting holes are on opposite corners, 22.2 mm apart along the body and 10.3 mm apart out from the door. The hole by the lever hinge is the one toward the outside. Two holes in one solid block take heat-set inserts. The screws thread into the brass. There is no nut, no slot, and no separate plate. Positive switch_slide_x_mm opens the gap."
    )
    lines.append(
        "Board is the D1 mini, %.1f x %.1f mm, just below the arm, shield facing out. USB is at the gap end. The antenna, about 8 mm, hangs past the metal. Vertical stops at the two blank antenna corners locate that end, and the middle of the antenna stays open. Matching stops at the USB corners are vertical too. Nothing is printed over the pin headers or over the top of the board, so the board drops on from above and those stops need no support. The screw clamp's tongue sits on the top face of the lower USB corner. The boss stops %.1f mm below that face, so the screw pulls the tongue down onto the board instead of bottoming on the tower. The screw boss sits off the port. The board sits below the rubber-band spool, and a bay about 23 mm long in front of the port clears a bulky power plug. The cable leaves out the front. Set the board down onto the shelf, then fit the screw clamp."
        % (p["esp_length_mm"], p["esp_width_mm"], CLAMP_BOSS_DROP)
    )
    lines.append(
        "Relay is the AZKO 1-channel module, Amazon B09G6H7JDT, listed as %.0f x %.0f x %.1f mm with four 3.1 mm holes. The listing does not give the hole spacing, so those holes are not used yet. The board sits below the D1 mini on four corner posts, with %.0f mm of air under it, so the metal leads under the relay can clear the pad and the module can be seated. A lip on the upper edge and one M3 clamp hold it. The clamp bar is on the lower edge toward the gap, and its underside sits on the top of the board. The bar is solid: it misses the high/low jumper, so the old notch is gone. The screw tower stops %.1f mm below the board, so a fully seated screw presses the bar onto the board. The heat-set insert sits 1.2 mm below the top of that tower, so the M3x6 pulls further before the threads are home. Screw terminals stay at the glass end, and the input pins at the gap end stay open. It switches the lights. The D1 mini still reads the limit switch."
        % (p["relay_length_mm"], p["relay_width_mm"], p["relay_height_mm"], RELAY_LEAD_CLEAR, CLAMP_BOSS_DROP)
    )
    lines.append(
        "Strip on hand is about 0.71 mm thick and 20.3 mm wide. No holes. Cut about 70 mm. The gap slit stays square. From there the slot bends on a 36 mm radius out the glass opening, so the strip can be fed through both. Bend a 6 mm tab down and seat it in the notch. Bend the end that sticks out back over the left side of the body."
    )
    lines.append(
        "Use the rubber bands you already have. Two round spools hold them: one on the moving arm, one growing out of the plate. The band sits in the groove between the flanges, on the plastic, clear of the metal strip. The yellow loops in the model are those bands. A band there pulls the arm spool down, and that rocks the feeler back down. The left-to-right barrel is only the hinge. Start with one 2.25 x 0.5 in band from the tactical pack. It is a little tight, so it pulls. The half-inch width bunches in the groove. The spools are plain rounds. The gap knuckle is the same cylinder, carried out to x -1.10, 1.5 mm past the meeting edge, so its round end sits past the rubber and the band cannot roll around that circle. There is no lip on the post. The flanges still keep the band off the strip edge. Add another band in the same groove if you want more pull. Do not stack bands up on the cap, above the groove. That seat stops returning the feeler. The 3.5 in bands are slack as a single loop."
    )
    lines.append(
        "Hinge pin is a scrap of %.2f mm filament, about 30 mm, running left to right on the rubber-band centerline. The pull is between the cheeks, so the band returns the arm instead of cocking it. The gap cheek is a flat face the rubber bands go around. The edges of that face are rounded so they do not cut the bands. The corner is a ball, with no square lip beside it. The top of each end is that same round, and the glass edge of each end is rounded back into the post. There is no pocket to thread the bands through. The gap end is a closed seat %.1f mm deep, so the tip stays put, and that end wall stays shut. The glass end is a pocket open toward you, with an end wall, only as tall as the filament. The floor leaves the bore flat and bends up at the glass end, so the filament is pushed up out of the hole. The walls around that pocket are flat on top and only as tall as the filament. The end wall stays. Slide it in from the glass end until it stops. Both holes are 2.10 mm. The cheeks sit 0.15 mm off the barrel. Each closed hole is a teardrop with the point up off the printer bed."
        % (p["filament_mm"], lay["base_a1"] - lay["axle_x0"])
    )
    lines.append(
        "Print on the Prusa Core One in PETG, 0.2 mm. The flat plate is 2.7 mm. The hinge and the boards stay on the 3.6 mm deck, so the pin does not move. Base, ESP clamp, and relay clamp need no supports. The ESP stops are vertical walls. The arm's feeler slope starts out flat, so support that curve. The STL files in export/ are already in printing orientation, one part each, lowest face on the bed. Base: flat back on the bed. Its peg cap is flat. The flange under that cap flares at 65 degrees from horizontal, steep enough for a 55 degree support threshold. The gap end of the hinge cylinder sticks out past the post and 1.1 mm past the meeting edge. A web under that nose runs down to the bed so the knuckle is not hanging on the short post. The edges of that support that face the rubber are rounded back into the plastic, so the band does not saw on a corner. Arm: the flat top face on the bed, hole left to right, roof pointing up. ESP clamp: flat. Relay clamp: flat."
    )
    lines.append(
        "Hardware: V-153-1C25, D1 mini, AZKO relay module B09G6H7JDT, the strip you measured, rubber bands from the packs you have, M3 heat-set inserts x4 from the AliExpress kit (the M3 that is 4.2 mm across and 4 mm long), M3x16 button screws x2 for the switch, M3x8 x1 for the ESP clamp, M3x6 x1 for the relay clamp, Command strips, about 30 mm of 1.75 mm filament. No nuts. Press an insert into the two switch holes, the ESP boss, and the relay boss. The clamps have no inserts. Each collar is a clearance hole with a seat the shape of the M3 button head, and that head clamps the bar down. The screw then tightens into the insert in the boss. A 5 mm insert does not fit these bosses."
    )
    lines.append(
        "This switch says the tongue is up. It does not measure the thumbturn."
    )
    lines.append(
        "Stile face used here is %.1f mm."
        % p["stile_width_mm"]
    )
    if warnings:
        lines.append("CHECK:")
        for item in warnings:
            lines.append(" - " + item)
    else:
        lines.append("Checks passed: one solid each, ruler in the gap, lever free at rest and pressed at full swing.")
    for item in report:
        lines.append(item)
    for r in range(1, 64):
        sheet.set("A%d" % r, "")
    for i, line in enumerate(lines):
        sheet.set("A%d" % (i + 1), line)
        try:
            sheet.mergeCells("A%d:F%d" % (i + 1, i + 1))
        except Exception:
            pass


def _on_bed(shape, flip_top_down=False):
    """Printing pose. Lowest face on Z=0, centered in XY, +Z up off the bed.

    The base and both clamps are already back-down. The arm's flat face is
    its top, so that part is turned 180 degrees about X before it is seated.
    """
    solid = shape.copy()
    if flip_top_down:
        solid.rotate(_v(0, 0, 0), _v(1, 0, 0), 180.0)
    bb = solid.BoundBox
    solid.translate(_v(-bb.Center.x, -bb.Center.y, -bb.ZMin))
    return solid


def _export(shapes):
    os.makedirs(EXPORT_DIR, exist_ok=True)
    import MeshPart

    def write_stl(shape, filename, flip_top_down=False):
        solid = _on_bed(shape, flip_top_down=flip_top_down)
        if solid.BoundBox.ZMin < -0.01 or solid.BoundBox.ZMin > 0.01:
            raise RuntimeError("%s did not sit on the bed (z=%.3f)" % (filename, solid.BoundBox.ZMin))
        if flip_top_down:
            area = 0.0
            for face in solid.Faces:
                if face.CenterOfMass.z > 0.35:
                    continue
                try:
                    normal = face.normalAt(0.5, 0.5)
                except Exception:
                    continue
                if normal.z < -0.85:
                    area += face.Area
            print("STL", filename, "bed face", round(area, 1))
            if area < 40.0:
                raise RuntimeError("%s top is not a flat bed face (%.1f mm^2)" % (filename, area))
        mesh = MeshPart.meshFromShape(Shape=solid, LinearDeflection=0.08, AngularDeflection=0.15)
        path = os.path.join(EXPORT_DIR, filename)
        mesh.write(path)
        print("STL", filename, "z", round(solid.BoundBox.ZMin, 3), round(solid.BoundBox.ZMax, 2))

    write_stl(shapes["Print_base"], "base.stl")
    write_stl(shapes["Print_arm"], "arm.stl", flip_top_down=True)
    write_stl(shapes["Print_esp_clamp"], "esp_clamp.stl")
    write_stl(shapes["Print_relay_clamp"], "relay_clamp.stl")
    for stale_name in (
        "sled.stl", "nutplate.stl", "cap.stl",
        "hat.stl", "idler_1.stl", "output.stl", "plate.stl", "collar.stl",
        "assembly_printed.step", "assembly_with_door.step",
    ):
        stale = os.path.join(EXPORT_DIR, stale_name)
        if os.path.exists(stale):
            os.remove(stale)
    tongue_dir = os.path.join(EXPORT_DIR, "tongue")
    if os.path.isdir(tongue_dir):
        for name in os.listdir(tongue_dir):
            os.remove(os.path.join(tongue_dir, name))
        os.rmdir(tongue_dir)


def _save_views(doc):
    if FreeCADGui is None or not App.GuiUp:
        return
    view = FreeCADGui.getDocument(doc.Name).ActiveView
    os.makedirs(EXPORT_DIR, exist_ok=True)
    for name, fn in (
        ("preview_iso.png", view.viewIsometric),
        ("preview_front.png", view.viewFront),
        ("preview_top.png", view.viewTop),
        ("preview_right.png", view.viewRight),
    ):
        fn()
        view.fitAll()
        view.saveImage(os.path.join(EXPORT_DIR, name), 1400, 1000, "White")


def _write_macro():
    text = (
        "import os, sys\n"
        "candidates = [\n"
        "    %r,\n"
        "]\n"
        "here = os.path.dirname(os.path.abspath(__file__))\n"
        "candidates.append(here)\n"
        "for path in candidates:\n"
        "    if path and path not in sys.path:\n"
        "        sys.path.insert(0, path)\n"
        "import importlib\n"
        "import tongue_model\n"
        "importlib.reload(tongue_model)\n"
        "tongue_model.rebuild(overwrite_params=False)\n"
        % HERE
    )
    local = os.path.join(HERE, "RebuildSynergyDoor.FCMacro")
    with open(local, "w", encoding="utf-8") as handle:
        handle.write(text)
    try:
        macro_dir = App.getUserMacroDir(True)
    except Exception:
        macro_dir = None
    folders = [HERE]
    if macro_dir:
        os.makedirs(macro_dir, exist_ok=True)
        folders.append(macro_dir)
        with open(os.path.join(macro_dir, "RebuildSynergyDoor.FCMacro"), "w", encoding="utf-8") as handle:
            handle.write(text)
    for folder in folders:
        for stale in ("RebuildDoorLockTongue.FCMacro", "RebuildDoorLockEncoder.FCMacro"):
            path = os.path.join(folder, stale)
            if os.path.exists(path):
                os.remove(path)


def _document():
    """The open tongue file, whether it is still named DoorLockTongue or synergy-door."""
    found = []
    for doc in App.listDocuments().values():
        label = getattr(doc, "Label", "") or ""
        if doc.Name in ("DoorLockTongue", "synergy_door", "SynergyDoor") or label in (
            "DoorLockTongue", "synergy-door",
        ):
            found.append(doc)
    for doc in found:
        if any(getattr(obj, "Name", "") == "Parameters" for obj in doc.Objects):
            return doc
    if found:
        return found[0]
    if os.path.exists(DOC_PATH):
        opened = App.openDocument(DOC_PATH)
        if any(getattr(obj, "Name", "") == "Print_base" or getattr(obj, "Name", "") == "Parameters" for obj in opened.Objects):
            return opened
        App.closeDocument(opened.Name)
    doc = App.newDocument("synergy_door")
    doc.Label = "synergy-door"
    return doc


def rebuild(overwrite_params=True, export=True):
    for doc in list(App.listDocuments().values()):
        if doc.Name.startswith("DoorLockEncoder") or getattr(doc, "Label", "") == "DoorLockEncoder":
            App.closeDocument(doc.Name)
    doc = _document()
    # The old empty synergy-door.FCStd may still be open. saveAs needs that path free.
    target = os.path.abspath(DOC_PATH)
    for other in list(App.listDocuments().values()):
        if other.Name == doc.Name:
            continue
        fname = getattr(other, "FileName", "") or ""
        if fname and os.path.abspath(fname) == target:
            App.closeDocument(other.Name)
    doc.Label = "synergy-door"
    params_sheet = None
    result_sheet = None
    for obj in doc.Objects:
        if obj.TypeId == "Spreadsheet::Sheet" and obj.Name == "Parameters":
            params_sheet = obj
        if obj.TypeId == "Spreadsheet::Sheet" and obj.Name == "Result":
            result_sheet = obj
    if params_sheet is None:
        params_sheet = doc.addObject("Spreadsheet::Sheet", "Parameters")
    if result_sheet is None:
        result_sheet = doc.addObject("Spreadsheet::Sheet", "Result")

    values = default_params()
    if not overwrite_params:
        values.update(read_params(params_sheet))
    _write_sheet_params(params_sheet, values, overwrite_params)
    p = read_params(params_sheet) if not overwrite_params else values
    # After a fresh write, aliases exist. Read back so Quantity cells still work next time.
    if overwrite_params:
        p = dict(values)

    lay = layout(p)
    _clear_geometry(doc)
    # Clearing removes the sheets' siblings only. Sheets stay. Re-find groups after.
    printed = doc.addObject("App::DocumentObjectGroup", "Printed")
    reference = doc.addObject("App::DocumentObjectGroup", "Reference")

    shapes = {}
    shapes["Print_base"] = make_base(p, lay)
    arm = make_arm(p, lay)
    shapes["Print_arm"] = arm
    shapes["Print_esp_clamp"] = make_esp_clamp(p, lay)
    shapes["Print_relay_clamp"] = make_relay_clamp(p, lay)
    shapes["Ref_ruler"] = make_ruler(p, lay, 0.0)
    shapes["Ghost_ruler"] = make_ruler(p, lay, lay["spin"])
    body, lever, terms = make_switch(p, lay)
    shapes["Ref_switch"] = body
    shapes["Ref_lever"] = lever
    pcb, can, usb = make_esp(p, lay)
    shapes["Ref_esp"] = pcb
    shapes["Ref_esp_can"] = can
    shapes["Ref_usb"] = usb
    relay_pcb, relay_body, relay_term = make_relay(p, lay)
    shapes["Ref_relay"] = relay_pcb
    shapes["Ref_relay_body"] = relay_body
    shapes["Ref_relay_term"] = relay_term
    refs = make_reference(p, lay)
    shapes["Ref_stile"] = refs["stile"]
    shapes["Ref_glass"] = refs["glass"]
    shapes["Ref_other"] = refs["other"]
    shapes["Ref_tongue"] = refs["tongue_down"]
    shapes["Ref_tongue_up"] = refs["tongue_up"]
    shapes["Ref_pin"] = refs["pin"]
    shapes["Ref_spring"] = refs["spring"]

    # The crown of the finger, not the old lug block. The press number is this
    # contact. The wall still uses the lug corners from layout.
    if "cam_crown" in lay:
        x0, y0, z0, x1, y1, z1 = lay["cam_crown"]
        lug = _box(x0, y0, z0, x1, y1, z1)
    else:
        lug = _box(
            lay["lug_x0"], lay["lug_y0"], lay["lug_z0"],
            lay["lug_x1"], lay["lug_y1"], lay["lug_z1"],
        )
    shapes["lug"] = lug
    shapes["lug_swung"] = _spin_x(lug, lay["hy"], lay["hz"], lay["spin"])
    shapes["Ghost_arm"] = _spin_x(arm, lay["hy"], lay["hz"], lay["spin"])

    report, warnings = _check(shapes, lay)
    lay["warnings"] = warnings

    _add(doc, "Print_base", shapes["Print_base"], PETG, 0, printed)
    _add(doc, "Print_arm", shapes["Print_arm"], PETG, 0, printed)
    _add(doc, "Print_esp_clamp", shapes["Print_esp_clamp"], PETG_DARK, 0, printed)
    _add(doc, "Print_relay_clamp", shapes["Print_relay_clamp"], PETG_DARK, 0, printed)
    _add(doc, "Ref_stile", shapes["Ref_stile"], STILE, 35, reference)
    _add(doc, "Ref_glass", shapes["Ref_glass"], GLASS, 70, reference)
    _add(doc, "Ref_other_leaf", shapes["Ref_other"], STILE, 55, reference)
    _add(doc, "Ref_tongue", shapes["Ref_tongue"], TONGUE, 0, reference)
    _add(doc, "Ref_tongue_locked", shapes["Ref_tongue_up"], TONGUE, 65, reference)
    _add(doc, "Ref_ruler", shapes["Ref_ruler"], SILVER, 0, reference)
    _add(doc, "Ref_switch", shapes["Ref_switch"], BLACK, 0, reference)
    _add(doc, "Ref_lever", shapes["Ref_lever"], SILVER, 0, reference)
    for i, term in enumerate(terms):
        _add(doc, "Ref_terminal_%d" % i, term, SILVER, 0, reference)
    _add(doc, "Ref_esp", shapes["Ref_esp"], BLUE, 0, reference)
    _add(doc, "Ref_esp_can", shapes["Ref_esp_can"], SILVER, 0, reference)
    _add(doc, "Ref_usb", shapes["Ref_usb"], USB, 0, reference)
    _add(doc, "Ref_esp_cable", _esp_cable(lay), BLACK, 0, reference)
    header_a, header_b = _esp_header_rows(lay)
    _add(doc, "Ref_esp_header_a", header_a, BLACK, 0, reference)
    _add(doc, "Ref_esp_header_b", header_b, BLACK, 0, reference)
    _add(doc, "Ref_relay_leads", _box(
        lay["relay_x0"] + 16.0, lay["relay_y0"] + 6.5, lay["pz"] + 0.4,
        lay["relay_x0"] + 36.0, lay["relay_y1"] - 6.5, lay["relay_pcb_z0"] - 0.3,
    ), SILVER, 30, reference)
    _add(doc, "Ref_relay", shapes["Ref_relay"], RELAY, 0, reference)
    _add(doc, "Ref_relay_body", shapes["Ref_relay_body"], BLUE, 0, reference)
    _add(doc, "Ref_relay_term", shapes["Ref_relay_term"], BLACK, 0, reference)
    _add(doc, "Ref_filament", shapes["Ref_pin"], PIN, 0, reference)
    _add(doc, "Ref_spring", shapes["Ref_spring"], RUBBER, 0, reference)
    for i, strip in enumerate(refs["strips"]):
        _add(doc, "Ref_strip_%d" % i, strip, FOAM, 20, reference)

    sw_screws = []
    inserts = []
    for yc, zc in zip(lay["hole_ys"], lay["hole_zs"]):
        # M3x16: 16 mm under the head, 19 mm from the outer face.
        sw_screws.append(_screw_x(
            lay["body_x1"] + 3.2, yc, zc, _switch_screw_overall(),
        ))
        inserts.append(_cyl_x(
            lay["wall_x1"] - INSERT_LEN_MM, lay["wall_x1"], yc, zc, INSERT_OD_R,
        ))
    _add(doc, "Ref_switch_screws", _fuse(sw_screws), STEEL, 0, reference)
    inserts.append(_cyl_z(
        lay["clamp_x"], lay["clamp_y"],
        lay["esp_boss_z"] - INSERT_LEN_MM, lay["esp_boss_z"], INSERT_OD_R,
    ))
    inserts.append(_cyl_z(
        lay["relay_clamp_x"], lay["relay_clamp_y"],
        lay["relay_boss_z"] - INSERT_LEN_MM, lay["relay_boss_z"], INSERT_OD_R,
    ))
    _add(doc, "Ref_inserts", _fuse(inserts), (0.72, 0.58, 0.20), 0, reference)
    _add(
        doc,
        "Ref_esp_screw",
        _screw(lay["clamp_x"], lay["clamp_y"], lay["clamp_z1"] - CLAMP_SEAT_DEPTH, 8.0),
        STEEL,
        0,
        reference,
    )
    _add(
        doc,
        "Ref_relay_screw",
        _screw(
            lay["relay_clamp_x"], lay["relay_clamp_y"],
            lay["relay_clamp_z1"] - CLAMP_SEAT_DEPTH, 6.0,
        ),
        STEEL,
        0,
        reference,
    )

    doc.recompute()
    _write_results(result_sheet, p, lay, warnings, report)
    if export:
        _export(shapes)
        try:
            doc.saveAs(DOC_PATH)
        except Exception:
            doc.save()
        _save_views(doc)
        _write_macro()
    print("WARNINGS %d" % len(warnings))
    for item in warnings:
        print(" -", item)
    for item in report:
        print(item)
    print("rise %.2f mm  tip_z %.2f" % (lay["tip_rise"], lay["tip_swing_z"]))
    return doc, lay
