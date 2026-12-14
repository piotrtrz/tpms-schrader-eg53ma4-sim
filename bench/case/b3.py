"""One B3 print set, two separate STEP fit studies. Run with build123d 0.14."""
from case import OUT, axial, block, board, coloured, export_assembly, make_lid, make_tray, post, top, print_mesh

folder = OUT / "B3"
folder.mkdir(exist_ok=True)


# Gap at factory header and printed height in mm. Measure before printing.
# Remaining height is shared equally by the two adhesive layers.
supports = {'RED': (1.60, 1.40), 'BLUE': (2.54, 2.20)}


def spacer(x, y, z, height):
    return block(x, y, z, 9, 6, height, .6)


def radio(red):
    # Nominal standoff above carrier, full bounding box of each daughterboard.
    # Allow for variation in board length and for spring + straight lead.
    pitch = 1.27 if red else 2.54
    name = 'RED' if red else 'BLUE'
    gap, height = supports[name]
    assert 0 < height < gap
    glue = (gap-height)/2
    print_mesh(spacer(0,0,0,height), folder / (name+'_spacer.stl'))
    bottom = top + gap
    x, rear, front, width, thickness = (
        (6.995, 4.27, 25.07, 12.4, 1.0) if red else
        (8.81, -6.45, 23.55, 15.1, 1.2)
    )
    module = block(x, (front+rear)/2, bottom, width, front-rear, thickness)
    module += block(x, 14 if red else 10.75, bottom+thickness,
                    width-.4, 13 if red else 7.5, 2.5)
    # Same silk outline and glue footprint for either board. Keep the factory header.
    assert x-width/2 < 3 and x+width/2 > 12 and rear < 10 and front > 16
    yield coloured(spacer(7.5,13,top+glue,height),'Bonded spacer','ivory')
    for z in (top, bottom-glue):
        yield coloured(spacer(7.5,13,z,glue),'Adhesive','orange')
    if red:
        module += block(x,23.8,top,8*pitch,pitch,gap)
    else:
        for px in (4,13.6):
            module -= post(px,rear+10,bottom-.1,3,thickness+.2)
        module += block(x,20.68,top,4*pitch,2*pitch,gap)
    for i in range(8):
        px = 2.55+i*pitch if red else 5+i//2*pitch
        py = 23.8 if red else 21.95-i%2*pitch
        # Round envelopes of square pins, trimmed to 1 mm below carrier.
        module += post(px, py, 2.4, .60 if red else .91, bottom+thickness+1.25-2.4)
    yield coloured(module, 'AS07-M1101S' if red else 'E07-M1101D',
                   'firebrick' if red else 'royalblue')
    if red:
        # Straight feed clears the edge before the first full turn.
        yield coloured(axial(3.0, -.5, bottom+thickness+.35, .6, rear+.5),
                       'Spring lead', 'gold')
        yield coloured(axial(3.0, rear-36, bottom+thickness+.35, 6, 36-rear-.5),
                       'Spring clearance', 'orange')
    else:
        yield coloured(axial(x, rear-36, bottom+thickness+.35, 6, 36),
                       'Spring clearance incl. lead', 'orange')


for red in (True, False):
    tray = coloured(make_tray(False, b3=True), 'B3 tray', 'steelblue')
    lid = coloured(make_lid(False, b3=True), 'B3 cover', 'lightsteelblue')
    items = list(board(b3=True))
    # Nearest SMD bodies under or beside module and adjacent to lid posts.
    for ref, x, y, w, h, z in [
        ('C6',2.55,27.2,.9,1.7,.95), ('C7',15,23.6,2.1,1.4,1.4),
        ('U2',10.8,26.8,3,3,1.6), ('C4',7.2,26.8,.9,1.7,.95),
        ('C5',14,26.85,1.4,2.1,1.4), ('C2',20.1,2.1,1.4,2.1,1.4),
        ('R1',20.2,4.9,1.7,.9,.7), ('C3',20.2,6.65,1.7,.9,.95),
        ('R6',20.15,8.5,1.7,.9,.7), ('U4',26.05,18.78,3,3,1.6),
        ('C8',26.05,16.06,1.7,.9,.95), ('R9',26.24,21.55,1.7,.9,.7),
        ('D2',19.85,21.12,.7,1.1,.6), ('D3',21.15,21.12,.7,1.1,.6),
        ('D4',23.85,21.12,.7,1.1,.6),
    ]:
        items.append(coloured(block(x,y,top,w,h,z),ref,'gray'))
    items.extend(radio(red))
    name = 'RED' if red else 'BLUE'
    export_assembly(name, tray, lid, items, folder)
    # OCCT adds trailing spaces to wrapped STEP records.
    step = folder / (name+'.step')
    step.write_text('\n'.join(line.rstrip() for line in step.read_text().splitlines())+'\n')
    for suffix in ('.stl', '_Lid.stl'):
        # Both module configurations must fit the exact same printable parts.
        tmp = folder / (name+suffix)
        common = folder / ('B3'+suffix)
        if red:
            tmp.replace(common)
        else:
            assert tmp.read_bytes() == common.read_bytes()
            tmp.unlink()
