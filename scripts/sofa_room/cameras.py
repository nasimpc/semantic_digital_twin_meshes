"""Room cameras in metres, shared by private comparisons and public previews."""


def view(position, target, lens, reference, framing, *, subject=None, portrait=False, near=.005, shift=0):
    return dict(position=position, target=target, lens_mm=lens, near_m=near, shift_y=shift,
                portrait=portrait, subject=subject, reference=reference + '.HEIC', framing=framing)


VIEWS = {
    'seating': view([5.02, .76, 1.48], [2.05, 3.2, 1.04], 25, 'sofa room2',
                    'Looking past the small sofas. The open top replaces the white ceiling.'),
    'tv': view([6.46, 1.22, 1.40], [6.68, 4.65, 1.13], 24, 'sofa room 13',
               'Pulled back to include the bench and more of the TV console.', portrait=True),
    'aisle': view([2.58, .86, 1.5], [6.6, 1.36, 1.01], 28, 'sofa_room10',
                  'Looking along the divider toward the chairs. The door side is open on the right.',
                  portrait=True),
    'robot': view([4.94, 1.12, .29], [2.30, 3.52, .55], 23, 'sofa_room6',
                  'Same approach at 29 cm. The small sofas obscure more of the stools.'),
    'front': view([2.15, 2.12, 1.17], [2.15, 4.12, .58], 26, 'large_sofa4',
                  'Straight on above the small sofas. The stools remain in the foreground.'),
    'rear': view([2.15, 6.32, 1.34], [2.15, 4.4, 1.34], 27, 'large_sofa2',
                 'Straight on with vertical lens shift. The camera looks through the window wall using a near clip.',
                 near=1.52, shift=-.28),
    'angle': view([4.04, 3.99, 1.51], [2.30, 4.14, .44], 26, 'large sofa5',
                  'Looking down the cushions from the right arm, slightly farther back.', portrait=True),
    'seam': view([1.84, 3.68, .592], [1.86, 3.82, .42], 35, 'large sofa5',
                 'Close crop of the first seat join from the front instead of along the sofa.',
                 subject='large_sofa_1/seat_1'),
    'arm': view([3.25, 3.63, .855], [3.09, 3.81, .715], 35, 'large_sofa3',
                'The near arm fills the frame. Looking down at its front corner.',
                subject='large_sofa_1/right_arm'),
    'support': view([2.88, 3.54, .125], [2.9965, 3.76, .135], 23, 'large_sofa4',
                    'Right front blade at floor level. The reference looks down from standing height.',
                    subject='large_sofa_1/right_front_blade'),
}

CURRENT = dict(VIEWS,
    small_arm=view([1.135, 2.472, .872], [1.276, 2.316, .720], 35, 'small sofa3',
                   'The first small sofa, looking over the outer arm.',
                   subject='small_sofa_1/right_arm'),
    small_rear=view([2.8, .71, 1.50], [2.8, 1.95, .50], 26, 'small sofa 1',
                    'Behind the second small sofa.', portrait=True),
    small_front=view([2.34, 3.10, 1.19], [3.90, 3.10, .455], 30, 'small sofa3',
                     'Above the stools, looking at the third small sofa.', portrait=True),
    console_gap=view([7.397, 2.561, .505], [7.58, 2.41, .405], 34, 'TV_self6',
                     'Detail of the panel gap in the TV console.'))


def shot(position, target, lens, *, subject=None, opened=False):
    return dict(position=position, target=target, lens_mm=lens, near_m=.005, shift_y=0,
                portrait=False, subject=subject, opened=opened)


PUBLIC = {
    'seating': VIEWS['seating'],
    'bench': shot([6.46, .74, 1.46], [6.68, 4.65, 1.01], 23),
    'robot': VIEWS['robot'],
    'chairs': shot([6.26, .4, .86], [7.6, .94, .31], 32),
    'seam': VIEWS['seam'],
    'small_arm': CURRENT['small_arm'],
    'stool': shot([1.775, 2.733, .46], [1.625, 2.885, .334], 23,
                  subject='wooden_stool_1/Corner band'),
    'chair': shot([7.24, .225, .603], [7.44, .373, .477], 28,
                  subject='AICOR Chair/Oak seat'),
    'lamp': shot([.54, 4.14, 1.744], [.399, 4.316, 1.891], 31,
                 subject='floor_lamp_1/Recessed diffuser'),
    'divider': shot([6.12, 3.317, .592], [5.973, 3.424, .437], 36,
                    subject='place_shelving_divider/bench_pad_1'),
    'console': shot([7.33, 2.90, .61], [7.57, 2.81, .497], 30,
                    subject='tv_console_centre_drawer_joint/Veneer'),
    'wall_display': shot([.346, 2.756, 1.66], [.19, 2.95, 1.704], 32,
                         subject='place_wall_screen/Convex objective'),
    'tv_display': shot([7.61, 2.103, .703], [7.77, 2.32, .627], 24,
                       subject='place_tv_screen/TV frame'),
    'window_handles': shot([3.958, 4.669, 1.058], [3.955, 4.90, 1.032], 32,
                           subject='place_window_2/Lever'),
    'window_corner': shot([4.682, 4.78, 1.832], [4.785, 4.95, 1.942], 32,
                          subject='place_window_2/Glazing bead'),
    'carpet': shot([.204, 2.50, .134], [.03, 2.56, 0], 32,
                   subject='aicor_sofa_room/Carpet'),
    'sockets': shot([.169, 3.126, .247], [.04, 2.95, .175], 28,
                    subject='aicor_sofa_room/Three sockets'),
    'open_console': shot([5.96, 2.74, 1.27], [7.58, 2.83, .56], 21, opened=True),
    'open_divider': shot([2.57, 3.41, 1.58], [5.57, 3.28, 1.03], 25, opened=True),
    'open_bench': shot([7.33, 1.642, 1.193], [5.88, 2.17, .426], 24, opened=True),
}
