"""Loose furniture, with its local origin on the floor and front toward -Y."""
from model import Model


def large_sofa():
    w, d, h = 2.04, 31*.0254, 28.5*.0254
    m = Model('large_sofa', [w, d, h],
              'Width is 204 cm, front-to-back depth is 31 inches and height is 28.5 inches. '
              'The seat height, arm thickness and blade profiles are estimates from five photographs.')
    m.info.update(body=m.name, movable=True)
    part = m.part
    arm, blade = .17, .007
    inner = w - 2*(arm + blade)
    base, seat = .156, .421
    for side, s in [('left', -1), ('right', 1)]:
        x = s*(w-arm)/2
        part(side+'_arm', 'leather', (x, 0, (h+base)/2), (arm, d, h-base), .011)
        for t in (-1, 1):
            part(side+'_welt', 'piping', (x+t*(arm/2-.002), 0, h-.005), (.003, d-.02, .003),
                 collision=False)
        # Each blade fills the gap between the arm and upholstery. The taller
        # rear pair supports the back across the narrow gap above the seat.
        px = s*(inner+blade)/2
        for end, sign, top in [('front', -1, .265), ('back', 1, .636)]:
            py = sign*(d/2-.023)
            part(side+'_'+end+'_blade', 'chrome', (px, py, (top+.004)/2),
                 (blade, .04, top-.004), .0008)
            part(side+'_'+end+'_glide', 'rubber', (px, py, .002), (.018, .046, .004))
        part(side+'_runner', 'chrome', (px, 0, base+.012), (blade, d-.086, .024), .001)

    span = inner/3
    for i in range(3):
        x = (i-1)*span
        part(f'seat_{i+1}', 'leather', (x, 0, (seat+base)/2), (span, d-.006, seat-base),
             .006, cushion=True)
        part(f'back_{i+1}', 'leather', (x, d/2-.096, (h+.444)/2), (span, .18, h-.444), .007)
        part('seat_welt', 'piping', (x, -d/2+.004, seat-.003), (span-.011, .003, .003),
             collision=False)
        part('back_welt', 'piping', (x, d/2-.185, h-.004), (span-.011, .003, .003),
             collision=False)
        # Leave a margin along the welt and clear the overhang of the back.
        m.surface(f'seat_{i+1}', x, -.095, seat, span-.03, d-.225, collision=f'seat_{i+1}')
    return m
