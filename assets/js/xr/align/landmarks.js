// Points on each car that can be found again on the real one, in the car's own frame (x forward, y up, z toward the passenger side, metres, on the ground in the middle of the car).
// Wheel hubs come from the published wheelbase, track and tyre size. The rest were measured on the garage's models after those were corrected to the published length, width and
// height, so they carry a larger doubt. s: how far off each number could be along x, y and z. n: which way the point faces, so nobody is asked to aim at something they can't see.
// main: used to line the car up. The others are kept back for the second, independent look.
const pair = (id, name, m, s, n, o = {}) => [{ id: id + 'L', name: 'Driver’s side ' + name, m: [m[0], m[1], -m[2]], s, n: [n[0], n[1], -n[2]], ...o }, { id: id + 'R', name: 'Passenger’s side ' + name, m, s, n, ...o }];
export const MARKS = {
  mustang: [
    ...pair('hubF', 'front wheel, center of the hub', [1.346, .343, .890], [.010, .012, .030], [.1, 0, 1], { main: 1, w: 3 }), ...pair('hubB', 'rear wheel, center of the hub', [-1.374, .343, .905], [.010, .012, .030], [-.1, 0, 1], { main: 1, w: 3 }),
    { id: 'nose', name: 'Pony badge in the grille', m: [2.241, .565, 0], s: [.030, .022, .008], n: [1, .1, 0], main: 1, w: 2 }, ...pair('lamp', 'headlight, back corner on the fender', [1.733, .678, .902], [.032, .022, .025], [.5, .2, .85], { main: 1, w: 1 }),
    ...pair('tail', 'tail light, outer top corner', [-2.099, .856, .747], [.030, .022, .025], [-.8, .2, .55], { w: 1 }), ...pair('glass', 'bottom corner of the windshield', [.598, .984, .721], [.035, .025, .030], [.4, .6, .7], { w: 1 }), { id: 'badge', name: 'GT badge on the back', m: [-2.292, .818, 0], s: [.030, .022, .010], n: [-1, .1, 0], w: 1 },
  ],
  brz: [
    ...pair('hubF', 'front wheel, center of the hub', [1.312, .3145, .832], [.010, .012, .028], [.1, 0, 1], { main: 1, w: 3 }), ...pair('hubB', 'rear wheel, center of the hub', [-1.263, .3145, .848], [.010, .012, .028], [-.1, 0, 1], { main: 1, w: 3 }),
    { id: 'nose', name: 'Subaru badge on the nose', m: [2.095, .577, 0], s: [.028, .020, .008], n: [1, .3, 0], main: 1, w: 2 }, ...pair('lamp', 'headlight, back corner on the fender', [1.527, .752, .742], [.030, .022, .025], [.4, .5, .75], { main: 1, w: 1 }),
    ...pair('tail', 'tail light, outer front corner', [-1.560, .862, .749], [.030, .022, .025], [-.5, .3, .8], { w: 1 }), { id: 'badge', name: 'Subaru badge on the trunk', m: [-2.030, .792, 0], s: [.028, .020, .010], n: [-1, .2, 0], w: 1 },
  ],
};
// inside the engine bay, for the finer second fit with the hood already open. From the bays modelled on photos (Ian's car; the BRZ's from its factory layout)
export const BAY = {
  mustang: [{ id: 'cap', name: 'Coolant bottle cap', m: [1.692, .826, .177], s: [.018, .015, .018] }, { id: 'boxwin', name: 'Middle of the intake box window', m: [1.745, .870, -.408], s: [.018, .015, .018] }, { id: 'throttle', name: 'Clamp where the intake tube meets the throttle body', m: [1.612, .790, .009], s: [.018, .018, .015] }, { id: 'strutR', name: 'Passenger’s side strut tower, center nut', m: [1.320, .944, .437], s: [.022, .015, .020] }, { id: 'strutL', name: 'Driver’s side strut tower, center nut', m: [1.320, .944, -.437], s: [.022, .015, .020] }],
  brz: [{ id: 'filter', name: 'Top of the oil filter', m: [1.450, .710, -.259], s: [.020, .018, .020] }, { id: 'alt', name: 'Middle of the alternator', m: [1.360, .757, .145], s: [.022, .018, .022] }, { id: 'manifold', name: 'Front middle of the intake manifold', m: [1.340, .780, 0], s: [.022, .020, .015] }, { id: 'strutR', name: 'Passenger’s side strut tower, center nut', m: [1.253, .824, .560], s: [.025, .018, .022] }],
};
export const markOf = (car, id) => MARKS[car].find(m => m.id === id), table = list => Object.fromEntries(list.map(q => [q.id, { m: q.m, s: q.s }]));
// where the tyres meet the floor
export const FEET = { mustang: [[1.346, 0, -.791], [1.346, 0, .791], [-1.374, 0, -.824], [-1.374, 0, .824]], brz: [[1.312, 0, -.760], [1.312, 0, .760], [-1.263, 0, -.775], [-1.263, 0, .775]] };
export const ENGINE = { mustang: [1.20, .60, 0], brz: [1.20, .50, 0] };
