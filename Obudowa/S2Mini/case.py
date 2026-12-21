"""WEMOS S2 Mini + E07. Units mm, origin at lower left of board, Z from bed.
Run with manifold3d 4.0.0 and numpy. STLs are already oriented for printing.
"""
from pathlib import Path
import struct
import numpy as np
from manifold3d import Manifold as M, Error

OUT = Path(__file__).parent
board_t, header, radio_t = 1.6, 2.54, 1.2
board_z = 6
surface = board_z + board_t
module = surface + header
split, roof, top = 11.2, 16.6, 18.6
button_y, tip = 5.10, 39.9
pins = [(2.4, 2.6), (47.4, 67.5)]


def box(x, y, z, X, Y, Z):
    return M.cube((X-x, Y-y, Z-z)).translate((x,y,z))


def post(x, y, z, end, radius, r2=-1):
    return M.cylinder(end-z, radius, r2, 48).translate((x,y,z))


def shell(z, end, inner_z, inner_end):
    shape = box(-2.5,-2.5,z,52.5,72.5,end)
    for x in (-3.6,53.6):
        for y in (18,54):
            shape += post(x,y,z,end,3.55)
            if z == 0:  # pilot for 2.5 x 12 mm plastics screw
                shape -= post(x,y,4.5,end+1,1.0)
            else:
                shape -= post(x,y,z-1,end+1,1.45)
    shape -= box(-.5,-.5,inner_z,50.5,70.5,inner_end)
    shape -= box(17.35,-4,8.0,33.35,1,16.5)
    # Side cheeks protect the PCB corners. Nothing encloses the rotating nut.
    for x in (14.2,33.85):
        shape += box(x,70.5,z,x+2.65,74.6,end)
    shape -= box(16.85,69,7.1,33.85,75,15.2)
    return shape


base = shell(0,split,2,split+1)
lid = shell(split,top,split-1,roof)
# U-shaped seat for the slider. The split in the walls closes its guide.
base += box(50.5,.4,0,57.5,10.3,split)
lid += box(50.5,.4,split,57.5,10.3,top)
y = button_y
lid -= box(49,y-2.1,10,59,y+2.1,15.1)
lid -= box(52,y-3.65,10,54.6,y+3.65,15.1)
slider = box(tip,y-1.8,split,59.7,y+1.8,14.75)
slider += box(53,y-3.3,split,54.6,y+3.3,14.75)
# Offset front-right clamp clears the slider path.
for x,Y in [(3,3),(3,67),(47,67),(47,3)]:
    base += post(x,Y,2,board_z,3)
    if (x,Y) != (47,3):
        lid += post(x,Y,surface+.10,roof,2.7)
lid += box(44,.2,surface+.10,49,2.5,roof)
for x,Y in pins:
    base += post(x,Y,board_z,board_z+1.25,.65,.43)
# LED sight hole, with a flared outer end.
lid -= post(33.05,4.0,roof-.2,top+.2,2.25,3.25)
# Bridge under radio. Short keys fit the two mounting holes.
bridge = box(18.1,62.34,surface,32.6,66.94,module)
for x in (20.55,30.15):
    bridge += post(x,64.64,module,module+.8,1.05,.84)
    # Bear on the annulus, leaving the locating key clear.
    lid += post(x,64.64,module+radio_t+.15,roof,2.25)
    lid -= post(x,64.64,module-.1,module+2.1,1.52)

def save(name, m):
    assert m.status() == Error.NoError and len(m.decompose()) == 1
    m = m.translate(tuple(-v for v in m.bounding_box()[:3]))
    mesh = m.to_mesh()
    tri = mesh.vert_properties[mesh.tri_verts,:3]
    normal = np.cross(tri[:,1]-tri[:,0], tri[:,2]-tri[:,0])
    sizes = np.linalg.norm(normal,axis=1)
    assert np.all(sizes>0)
    with (OUT / (name+'.stl')).open('wb') as f:
        f.write(struct.pack('<80sI',name.encode(),len(tri)))
        for n,t in zip(normal/sizes[:,None],tri):
            f.write(struct.pack('<12fH',*n,*t.flatten(),0))
    print(name, np.round(m.bounding_box()[3:],2), round(m.volume()),'mm3')


pcb = box(0,0,board_z,50,70,surface)
for x,Y in pins:
    pcb -= post(x,Y,5,9,.9)
esp = box(12.65,2,module,38.05,36.3,module+1.6)
rf = box(17.85,44.64,module,32.85,74.64,module+radio_t)
for x in (20.55,30.15):
    rf -= post(x,64.64,9,13,1.42)
ports = box(18,-6,8.6,32,1,16) + box(22,74.64,7.6,28.7,84,14)
# 12 mm swept diameter for the removable antenna and nut.
nut = M.cylinder(30,6,6,64).rotate((-90,0,0)).translate((25.35,75,10.74))
assert ((base+lid)^nut).volume() < 1e-6
fixed = [base,lid,bridge,pcb,esp,rf,ports]
for i,a in enumerate(fixed):
    for j,b in enumerate(fixed[:i]):
        assert (a^b).volume() < 1e-6, (i,j)
    for dx in (0,-.5,-1):
        assert (a^slider.translate((dx,0,0))).volume() < 1e-6, i
save('Korpus',base)
save('Pokrywa',lid.rotate((180,0,0)))
save('Przycisk',slider)
save('Podpora',bridge)
# Fallback lengths change only the contact face, keeping the stop in place.
save('Przycisk_dluzszy',slider + box(tip-.5,y-1.8,split,tip+.1,y+1.8,14.75))
save('Przycisk_krotszy',slider - box(38,1,11,tip+.5,9,16))
