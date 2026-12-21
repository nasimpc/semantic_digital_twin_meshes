"""Shaped upholstery skins and their sewn upper edges, in link-local metres."""
import bpy
import numpy as np

from leather import TILE_METRES


def crease(x, y, start, end, width, bend):
    """A tapered valley with two raised lips. Bend is the bow at midspan."""
    dx, dy = np.subtract(end, start)
    x, y = x-start[0], y-start[1]
    length = np.hypot(dx, dy)
    t = (x*dx + y*dy)/length**2
    r = ((x*dy - y*dx)/length - bend*4*t*(1-t))/width
    return (r*r-1)*np.exp(-.5*r*r - 12*(t-.5)**2)


def seat_folds(x, y, side):
    # The left seat has a fan from the front and a shorter set at the rear.
    # The right has a local compressed hollow. Both pull at the shared seam.
    if side < 0:
        folds = [((-.18,-.21), (-.01,.14), .013,.036),
                 ((-.15,-.17), (.02,.13), .009,.037),
                 ((-.10,-.18), (.05,.10), .008,.027),
                 ((-.03,-.08), (.10,.13), .013,.016),
                 ((-.07,-.41), (.04,-.20), .010,-.014),
                 ((-.02,-.40), (.10,-.21), .008,-.012),
                 ((.04,-.40), (.13,-.23), .008,-.014)]
    elif side > 0:
        folds = [((.03,-.13), (.23,.02), .012,-.028),
                 ((.07,-.15), (.24,-.02), .009,-.026),
                 ((.08,-.16), (.20,-.08), .009,-.020),
                 ((-.06,-.12), (.24,.09), .012,-.026),
                 ((.02,.08), (.20,.15), .012,.022)]
    else:
        folds = [((-.26,-.22), (-.04,.10), .018,-.033),
                 ((-.18,-.14), (.10,.07), .014,-.025),
                 ((.00,-.15), (.22,.15), .013,-.024)]
    relief = sum(crease(x, y, *line) for line in folds)
    if side == 0:
        relief += .65*crease(x, y, (-.292,-.407), (-.12,-.216), .009, -.012)
        relief += .47*crease(x, y, (-.278,-.385), (-.17,-.205), .008, -.005)
        relief += .44*crease(x, y, (.281,-.36), (.12,-.19), .011, .009)
    else:
        relief += .38*crease(side*x, y, (-.28,-.38), (-.15,-.21), .008, .016)
        relief += .44*crease(side*x, y, (-.29,-.35), (-.14,-.24), .011, .011)
    return .00245*relief


def dress(points, half, kind, side):
    """Compress the skin and the cord together so the piping follows the rim."""
    x, y, z = points.T
    u, v, w = (points / half).T
    dx = half[0] - np.abs(x)
    top = ((w+1)*.5)**3
    if kind == 'arm':
        # A soft crown rolls off the narrow upper face. Preserve the measured
        # outer planes and the floor-to-arm height.
        wrinkles = .5 + .5*np.sin(49*y+4*u+side) * np.sin(28*y-2*u)
        z -= top*(.0028*u*u + .0013*v**8 + .0007*wrinkles)
        z += half[2]-z.max()
    elif kind == 'back':
        # Most tension is visible at the outside where the panel meets an arm.
        if side:
            for i in range(4):
                y -= .0038*((1-v)*.5)**3*crease(
                    side*x, z, (.28,-.15+i*.027), (.11+i*.032,.06+i*.025), .012, .012)
        y += v*(.002*(1-u*u)*(1-w*w) - .0015*np.exp(-dx/.022))
        z += .0035*(1-u*u)*np.sin(9*x+side) - .0025*top*(u**6+v**6)
        z -= .004
    else:
        # Keep folds on the usable part of the seat within the 3 mm contact
        # tolerance. The pronounced rounding occurs outside the placement area.
        wear = np.exp(-((x-side*.094)**2+(y+.086)**2)/.024)
        rise = .001 - .0022*wear - .0032*np.exp(-dx/.021)
        rise += seat_folds(x, y, side)
        rise += .00024*np.sin(33*x+17*y+side)*np.cos(21*y-8*x)
        z += top*.0028*np.tanh(rise/.0028)
        y += v*.0018*(1-u*u)*(1-w*w)
        # A shallower seam across the taut vertical skirt than on the cushion.
        x += np.sign(x)*np.minimum(.005, dx*.6)*np.exp(-dx/.014)*np.abs(v)**8*(1-w**8)


def shell(half, radius, spacing):
    # Index the six faces on a common lattice, sharing their rounded edges.
    axes = []
    for h, step in zip(half, spacing):
        edge = np.linspace(h, h-radius, 5, endpoint=False)
        middle = np.linspace(radius-h, h-radius, int(2*h/step)+1)
        axes.append(np.r_[-edge, middle, edge[::-1]])
    shape = tuple(map(len, axes))
    lattice = np.arange(np.prod(shape)).reshape(shape)
    faces = []
    uv = []
    for axis in range(3):
        grid = lattice.transpose(axis, (axis+1)%3, (axis+2)%3)
        for plane in (grid[0, ::-1], grid[-1]):
            quads = np.stack([plane[:-1,:-1], plane[1:,:-1],
                              plane[1:,1:], plane[:-1,1:]], axis=-1).reshape(-1, 4)
            faces.append(quads)
            cols = [i for i in range(3) if i != axis]
            indices = np.unravel_index(quads.ravel(), lattice.shape)
            uv.append(np.column_stack([axes[i][indices[i]] for i in cols]))
    keys, inverse = np.unique(np.concatenate(faces).ravel(), return_inverse=True)
    points = np.column_stack([a[i] for a, i in zip(axes, np.unravel_index(keys, lattice.shape))])
    core = np.clip(points, radius-half, half-radius)
    delta = points-core
    skin = core + radius*delta/np.linalg.norm(delta, axis=1, keepdims=True)
    return skin, inverse.reshape(-1, 4), np.concatenate(uv)


def cord(half, radius):
    # Sweep a round cord along the shoulder of the upper panel. Take short
    # steps at the four corners to keep an unbroken highlight in close views.
    a, b, h = half-radius
    path = []
    for i, (x, y) in enumerate(((a,b), (-a,b), (-a,-b), (a,-b))):
        for t in np.linspace(i, i+1, 8, endpoint=False)*np.pi/2:
            path.append((x, y, np.cos(t), np.sin(t)))
        for f in np.linspace(0, 1, int(2*abs(y if i%2 else x)/.006), endpoint=False):
            if i%2:
                path.append((x, y*(1-2*f), np.sign(x), 0))
            else:
                path.append((x*(1-2*f), y, 0, np.sign(y)))
    x, y, nx, ny = np.array(path).T[:, :, None]
    angle = np.arange(8)*np.pi/4
    r = .69*radius + .0013*np.cos(angle)
    z = h + .70*radius + .0013*np.sin(angle)
    points = np.stack(np.broadcast_arrays(x+r*nx, y+r*ny, z), axis=-1)
    index = np.arange(len(path)*8).reshape(-1, 8)
    forward = np.roll(index, -1, axis=0)
    faces = np.stack([index, forward, np.roll(forward, -1, axis=1),
                      np.roll(index, -1, axis=1)], axis=-1)
    return points.reshape(-1, 3), faces.reshape(-1, 4)


def stitches(half, radius):
    """Short raised lengths of thread with the ends sunk into the skin."""
    points = []
    for axis in (0, 1):
        length = half[axis]-radius
        count = int(2*length/.004)
        for side in (-1, 1):
            centres = np.linspace(-length+.002, length-.002, count)
            along = centres[:, None] + [-.0019,-.0013,.0013,.0019,.0019,.0013,-.0013,-.0019]
            edge = side*(half[1-axis]-radius) + np.repeat([-.00022,.00022], 4)
            height = half[2] + np.tile([-.00035,.00032,.00032,-.00035], 2)
            coords = np.stack(np.broadcast_arrays(along, edge, height), axis=-1)
            if axis == 1:
                coords = coords[:, ::-1, [1, 0, 2]]
            points.append(coords.reshape(-1, 3))
    points = np.vstack(points)
    i = np.arange(0, len(points), 8)[:, None, None]
    faces = i + np.array([[0,1,6,7], [1,2,5,6], [2,3,4,5]])
    return points, faces.reshape(-1, 4)


def panel(name, kind, center, size, leather, piping):
    half = np.array(size)/2
    side = np.sign(center[0])
    spacing = {'seat': (.005, .006, .035), 'back': (.007, .015, .007),
               'arm': (.009, .009, .038)}[kind]
    radius = .012 if kind == 'arm' else .009
    skin, quads, uv = shell(half, radius, spacing)
    welt, faces = cord(half, radius)
    thread, seams = stitches(half, radius)
    points = np.vstack([skin, welt, thread])
    dress(points, half, kind, side)
    mesh = bpy.data.meshes.new(name)
    trim = np.vstack([faces, seams+len(welt)])
    mesh.from_pydata(points.tolist(), [], np.vstack([quads, trim+len(skin)]).tolist())
    mesh.materials.append(leather)
    mesh.materials.append(piping)
    mesh.polygons.foreach_set('use_smooth', np.ones(len(mesh.polygons), dtype=bool))
    mesh.polygons.foreach_set('material_index', np.repeat([0, 1], [len(quads), len(trim)]).astype('i'))
    coords = np.zeros((len(mesh.loops), 2), dtype='f')
    # Allow for local stretch around the foam. Slight warping breaks up
    # repeated marks on the large planes while keeping grain pitch close.
    uv += center[:2]
    uv += .005*np.sin(18*uv[:, ::-1]+6*uv)
    coords[:len(uv)] = uv/TILE_METRES
    mesh.uv_layers.new().data.foreach_set('uv', coords.ravel())
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = center
