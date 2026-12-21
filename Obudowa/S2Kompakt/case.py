"""Two shortened S2 Mini cases. Run with manifold3d 4.0 and numpy.
Coordinates in mm from the lower left of the trimmed PCB, z from bed.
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
pitch = 2.54
pins = [(2.4, 2.6), (47.4, 2.6)]
front = -1.7
first = 8.10  # row 02
button_y = first - 5.54


def box(x, y, z, X, Y, Z):
    return M.cube((X-x, Y-y, Z-z)).translate((x,y,z))


def post(x, y, z, end, radius, r2=-1):
    return M.cylinder(end-z, radius, r2, 48).translate((x,y,z))


def save(folder, name, m):
    assert m.status() == Error.NoError and len(m.decompose()) == 1
    m = m.translate(tuple(-v for v in m.bounding_box()[:3]))
    mesh = m.to_mesh()
    tri = mesh.vert_properties[mesh.tri_verts,:3]
    normal = np.cross(tri[:,1]-tri[:,0], tri[:,2]-tri[:,0])
    sizes = np.linalg.norm(normal,axis=1)
    assert np.all(sizes>0)
    folder.mkdir(exist_ok=True)
    with (folder / (name+'.stl')).open('wb') as f:
        f.write(struct.pack('<80sI',name.encode(),len(tri)))
        for n,t in zip(normal/sizes[:,None],tri):
            f.write(struct.pack('<12fH',*n,*t.flatten(),0))
    print(folder.name,name,np.round(m.bounding_box()[3:],2))


def design(inline):
    folder = OUT / ('Liniowa' if inline else 'Polowa')
    length = 60.2 if inline else 35
    # ESP centre E:N or H:Q. Radio centre H:K or B:E.
    e = 25.35 if inline else 32.97
    r = 25.35 if inline else 10.11
    row = 14 if inline else 3
    pin1 = first + (row-2)*pitch
    holes = pin1+18.4
    end = pin1+28.4
    rear = end-.10
    tip = e+14.55
    y = button_y

    def shell(z, high, inner_z, inner_end):
        shape = box(-2.5,front,z,52.5,rear,high)
        for x in (-2.7,52.7):
            for Y in (13,length-4):
                shape += post(x,Y,z,high,3.15)
                if z == 0:
                    shape -= post(x,Y,4.5,high+1,1.0)
                else:
                    shape -= post(x,Y,z-1,high+1,1.45)
        shape -= box(-.5,-.5,inner_z,50.5,rear-2,inner_end)
        shape -= box(e-9,-4,8,e+9,1,16.5)
        shape -= box(r-8.5,rear-3,7.1,r+8.5,rear+1,15.2)
        return shape

    base = shell(0,split,2,split+1)
    lid = shell(split,top,split-1,roof)
    base += box(50.5,front,0,56,7.5,split)
    lid += box(50.5,front,split,56,7.5,top)
    lid -= box(49,y-2.1,10,59,y+2.1,15.1)
    lid -= box(51.45,y-3.5,10,54.05,y+3.5,15.1)
    lid -= post(e+7.7,1.65,roof-.2,top+.2,2,2.55)

    pcb = box(0,0,board_z,50,length,surface)
    for x,Y in pins:
        base += post(x,Y,2,board_z,2.55)
        base += post(x,Y,board_z,board_z+1.25,.65,.43)
        pcb -= post(x,Y,5,9,.9)
        base += box(x-1.6,length-5,2,x+1.6,length,board_z)
        base += box(x-1.6,length+.65,2,x+1.6,rear-1.8,surface)
    lid += box(.3,.4,surface+.10,4.6,4.8,roof)
    lid += box(47,5.1,surface+.10,49.8,8.1,roof)
    lid += box(.1,length-5,surface+.10,1.95,length-.6,roof)
    lid += box(46.65,length-5,surface+.10,49.85,length-.6,roof)

    bridge = box(r-7.25,holes-2.3,surface,r+7.25,holes+2.3,module)
    rf = box(r-7.5,pin1-1.6,module,r+7.5,end,module+radio_t)
    assert holes+2.3 < length
    for x in (r-4.8,r+4.8):
        bridge += post(x,holes,module,module+.8,1.05,.84)
        lid += post(x,holes,module+radio_t+.15,roof,2.25)
        lid -= post(x,holes,module-.1,module+2.1,1.52)
        rf -= post(x,holes,9,13,1.42)

    esp = box(e-12.7,-.3,module,e+12.7,34,module+1.6)
    usb = box(e-4.6,first-9.9,module+1.6,e+4.6,5,module+4.9)
    # Plug overmould allowance up to 1 mm behind the front face.
    cable = box(e-8,-20,8.3,e+8,front+1,16.3)
    sma = box(r-3.35,end,7.6,r+3.35,end+10,14)
    nut = M.cylinder(30,6,6,64).rotate((-90,0,0)).translate((r,end+.2,10.74))
    headers = box(r-5.08,pin1-1.27,2.5,r+5.08,pin1+3.81,module)
    for x in (e-11.43,e+11.43):
        headers += box(x-1.27,first-1.27,2.5,x+1.27,first+7.5*pitch,module)
    enclosure = base+lid
    for item in (headers,nut,cable):
        assert (enclosure^item).volume() < 1e-6
    fixed = [base,lid,bridge,pcb,esp,rf,usb,sma]
    for i,a in enumerate(fixed):
        for j,b in enumerate(fixed[:i]):
            assert (a^b).volume() < 1e-6, (i,j)
    for name,m in [('Korpus',base),('Pokrywa',lid.rotate((180,0,0))),('Podpora',bridge)]:
        save(folder,name,m)
    for suffix,delta in [('',0),('_dluzszy',-.5),('_krotszy',.5)]:
        slider = box(tip+delta,y-1.8,split,58.2,y+1.8,14.75)
        slider += box(52.45,y-3.15,split,54.05,y+3.15,14.75)
        for dx in (0,-.5,-1):
            for item in fixed:
                assert (item^slider.translate((dx,0,0))).volume() < 1e-6
        save(folder,'Przycisk'+suffix,slider)


if __name__ == '__main__':
    design(False)
    design(True)
