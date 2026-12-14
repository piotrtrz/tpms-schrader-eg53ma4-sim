"""B1 fit prototype. mm. Origin at the PCB's upper left, with Y towards USB.
Build with Python 3.12 and build123d 0.14. STL parts are oriented for printing.
"""
from pathlib import Path
from collections import Counter
import struct
from build123d import (Align, Axis, Box, Color, Compound, Cylinder, Pos, Rot,
                       export_step, export_stl, fillet, Plane, Polygon, extrude)

OUT = Path(__file__).parent
board_z, top, ceiling = 3.4, 5.0, 14.6
gap = 0.25                     # at rest, between plunger and nominal cap
sma_diameter = 6.7             # provisional clearance hole for bulkhead connector
usb_x, led_x = 22.25, 28.75
switches = (33.75,)
centred = (Align.CENTER, Align.CENTER, Align.MIN)

def block(x, y, z, w, h, depth, r=0):
    b = Box(w,h,depth,align=centred)
    if r:
        b = fillet(b.edges().filter_by(Axis.Z),r)
    return Pos(x,y,z) * b

def post(x, y, z, d, length):
    return Pos(x,y,z) * Cylinder(d/2,length,align=centred)

def axial(x, y, z, d, length):
    return Pos(x,y,z) * Rot(-90,0,0) * Cylinder(d/2,length,align=centred)

def coloured(part, name, colour):
    part.label, part.color = name, Color(colour) if isinstance(colour,str) else colour
    return part

def print_mesh(part, path):
    export_stl(part, path, ascii_format=False)
    # Snap near-zero coordinates after rotating the lid. Otherwise adjacent
    # triangles can differ on the coordinate planes due to rounding.
    data = bytearray(path.read_bytes())
    edges = Counter()
    for pos in range(84, len(data), 50):
        vertices = []
        for offset in (12, 24, 36):
            point = struct.unpack_from('<3f', data, pos + offset)
            point = tuple(0.0 if abs(v) < 1e-8 else v for v in point)
            struct.pack_into('<3f', data, pos + offset, *point)
            assert point[2] >= 0
            vertices.append(point)
        for i in range(3):
            edges[vertices[i-1], vertices[i]] += 1
    assert all(a != b and count == edges[b, a] == 1 for (a, b), count in edges.items())
    path.write_bytes(data)

def footprint(sma, b3=False):
    if b3:
        assert not sma
        return (-7.525, 79.55)
    # Centre and full length along Y. Allow room across the entire antenna end.
    return (10.95, 42.6) if sma else (2.475, 59.55)

def make_tray(sma, b3=False):
    mid, depth = footprint(sma, b3)
    b = block(22.25,mid,0,49,depth,ceiling,3)
    b -= block(22.25,mid,1.8,45.3,depth-3.7,18,1.15)
    # USB cutout accommodates the plug moulding and allows insertion at an angle.
    b -= block(usb_x,31,3.55,13.4,6,6.6)
    if sma:
        b -= axial(6,-12,8.0,sma_diameter,6)
    # Rails sit under the laminate. Allow clearance for USB retention tabs.
    for x,y,w,h in [(3,9,4,12),(21,4,7,6),(40,7,6,8),(14,26,4,5),(41,23,4,10)]:
        b += block(x,y,1.79,w,h,board_z-1.79)
    for x in switches:
        b += post(x,21.45,1.79,6,board_z-1.79)
    for x in ((11,22) if b3 else (4,11,22)):
        b += block(x,-1,1.79,3.5,1.55,3.2)
    for x in (11,38):
        b += block(x,30.36,1.79,4,.4,3.4)
    for x in (-.32,44.82):
        for y in (5,22):
            b += block(x,y,1.79,.32,4,3.2)
    for x in (-.35,44.85):
        for y in (-3 if sma else (-38 if b3 else -18),25):
            b -= axial(x,y-1.6,13.55,1.4,3.2)
    return b

def make_lid(sma, b3=False):
    mid, depth = footprint(sma, b3)
    a = block(22.25,mid,ceiling,49,depth,1.6,3)
    # Short friction tabs inside the rim. Avoid the SMA nut and USB opening.
    for x in (0.25,44.25):
        for y in (-3 if sma else (-38 if b3 else -18),25):
            a += block(x,y,12.8,1.2,6,2)
            a += axial(-.18 if x<1 else 44.68,y-1,13.55,.88,2)
    for y in (-7.82 if sma else (-44.77 if b3 else -24.77),29.72):
        a += block(30 if y<0 else 10,y,12.8,9,1.2,2)
    # Retain the board on bare areas. All pogo contacts remain accessible
    # when the board is taken out of the tray.
    for x,y in [(18,6) if b3 else (10,1.05),(41,15.45),(36,28.5),(4,27.7)]:
        a += post(x,y,top+.15,1.7,ceiling-top)
    for x in switches:
        # Leave a printable web between the slot and the LED aperture.
        centre = x + .4
        half_width = 3.2
        assert centre - half_width - .41 >= led_x + .9 + .8
        for sign in (-1,1):
            a -= block(centre+sign*half_width,16.5,14,0.82,20,4)
            a -= post(centre+sign*half_width,6.5,14,1.4,4)
        a -= block(centre,26.2,14,2*half_width+.82,.8,4)
        # Recess underside to leave 1.0 mm at the flexure.
        a -= block(centre,12.5,14.5,2*half_width,13,0.7)
        a += post(x,21.45,top+1.5+gap,2.4,ceiling-(top+1.5+gap)+.1)
        # Travel stop at the free end meets bare FR4, away from solder joints.
        a += post(x,24.92,top+.7,1.25,ceiling-top)
    a -= post(led_x,22.5,14,1.8,4)
    # Recessed NEXT marking.
    arrow = Polygon((32.65,19.5), (35.65,21.45), (32.65,23.4), align=None)
    a -= Pos(0,0,15.75) * extrude(arrow, amount=.6)
    return a

def board(b3=False):
    pcb = block(22.25,15,board_z,44.5,30,1.6)
    if b3:
        for i in range(8):
            pcb -= post(2.55+i*1.27,23.8,3,.75,3)
            pcb -= post(5+i//2*2.54,21.95-i%2*2.54,3,1.05,3)
    else:
        pcb -= post(16.95,1.05,3,.85,3)
    for i in range(5):
        pcb -= post(41.1,27.8-2.54*i,3,.5,3)
    yield coloured(pcb,'PCB','seagreen')
    yield coloured(block(34,4,top,18,20,3.2),'ESP32 + antenna','silver')
    if not b3:
        yield coloured(block(10.15,12.2,top,14,20,3.2),'E07','darkgreen')
    yield coloured(block(usb_x,27.35,top,9,7.35,3.4),'USB C','silver')
    for x in switches:
        yield coloured(block(x,21.45,top,5.1,5.1,1.5),'SW','gray')
    yield coloured(block(led_x,22.5,top,1.25,2,1.1),'LED','gold')

def export_assembly(name, tray, lid, items, out):
    for part in (tray, lid):
        assert part.is_valid and len(part.solids()) == 1
    for i,part in enumerate([tray,lid]+items):
        for other in ([tray,lid]+items)[:i]:
            overlap = part.intersect(other)
            assert not overlap or sum(s.volume for s in overlap.solids())<1e-5, (part.label,other.label)
    # Convert KiCad's downwards Y to a right-handed assembly, Z up.
    # Viewed from above USB must be at bottom centre, pogo pads on the right.
    tray, lid = tray.mirror(Plane.XZ), lid.mirror(Plane.XZ)
    for i, original in enumerate(items):
        items[i] = coloured(original.mirror(Plane.XZ),original.label,original.color)
    print_mesh(Pos(0,0,16.2)*Rot(180,0,0)*lid, out/(name+'_Lid.stl'))
    export_step(Compound(children=[tray,lid]+items), out/(name+'.step'))
    print_mesh(tray, out/(name+'.stl'))
    print(name, 'OK')


if __name__ == "__main__":
    for sma in (False,True):
        name = 'SMA' if sma else 'Spring'
        lid = coloured(make_lid(sma),'Cover','lightsteelblue')
        tray = coloured(make_tray(sma),'Tray','steelblue')
        items = list(board())
        # Simplified clearance volumes. No claim of fit for a particular cable.
        if sma:
            items.extend([coloured(axial(6,-17,8.0,6.35,8.5),'Thread','gold'),
                          coloured(axial(6,-8.5,8.0,10.5,6),'Shoulder','gold')])
        else:
            # AILM005 nominal 24.6 mm with a 20.1 mm winding, 2 mm bent leg.
            spring = axial(16.95,-23.55,5.25,5,20.1)
            spring += axial(16.95,-3.5,5.25,.5,4.55)
            spring += post(16.95,1.05,3.25,.5,2)
            items.append(coloured(spring,'AILM005 envelope','orange'))
        export_assembly(name, tray, lid, items, OUT)
