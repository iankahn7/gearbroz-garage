// Andre's BRZ: hood and engine bay, stock FA24D. Layout measured from a ZD8 reference photo (scripts/engine-bays); Andre's own bay has not been photographed yet.
// Fill in a part's "mod" block when something is fitted. Nothing in it is shown until it has a real value (see mus-bay.js).
const V = '?v=1', A = '/assets/bay/brz';
const mod = o => ({ brand: null, model: null, price: null, sponsor: null, links: { product: null, affiliate: null, video: null }, before: null, after: null, options: [], ...o });

export const BAY = {
  car: 'brz', title: 'Engine bay', owner: 'Andre’s 2023 Subaru BRZ Limited', files: { model: A + '.glb' + V, meta: A + '.json' + V, labels: A + '-labels.webp' + V },
  hinge: [.700, .866, 0], open: 52, over: 2.3, pop: 1.5, span: [1.25, .75], time: { open: 2.20, close: 2.0 }, rodBow: [.40, 0, 0], hide: null,
  paint: { color: 0xdfe2e6, metal: .10, rough: .30, bottle: [.66, .66, .62] },
  floor: (x, z) => Math.abs(z) < .90 && x > -2.15 && x < 2.14 ? (x < .60 ? 1.40 : x < .95 ? 1.10 : x < 1.7 ? .92 : .82) : .30,
  stage: { p: [4.4, 1.80, -2.9], t: [1.15, .85, 0], f: 30, tall: { p: [6.2, 2.5, -3.9], f: 40 } },
  views: [
    { id: 'overview', name: 'Overview', p: [2.95, 1.96, -.42], t: [1.26, .73, -.01], f: 36, tall: { p: [3.15, 2.22, -.22], t: [1.32, .70, 0], f: 56 } },
    { id: 'driver', name: 'Driver side', p: [1.98, 1.52, -1.44], t: [1.28, .69, -.12], f: 40, tall: { p: [2.10, 1.78, -1.74], f: 54 } },
    { id: 'pass', name: 'Passenger side', p: [1.98, 1.52, 1.44], t: [1.28, .69, .12], f: 40, tall: { p: [2.10, 1.78, 1.74], f: 54 } },
    { id: 'top', name: 'Top down', p: [1.92, 2.10, .001], t: [1.30, .68, 0], f: 44, tall: { p: [2.34, 2.04, .001], t: [1.36, .70, 0], f: 58 } },
    { id: 'engine', name: 'Engine', p: [1.98, 1.34, -.24], t: [1.24, .73, .0], f: 36, tall: { p: [2.08, 1.48, -.24], f: 52 } },
    { id: 'boxer', name: 'Boxer detail', p: [1.60, 1.12, -.12], t: [1.16, .76, .0], f: 34, tall: { p: [1.68, 1.22, -.12], f: 48 } },
    { id: 'under', name: 'Hood underside', p: [2.62, .92, -.40], t: [1.20, 1.26, 0], f: 46, tall: { p: [3.05, .92, -.40], f: 60 } } ],
  parts: {
    engine: { name: '2.4L FA24D boxer', kind: 'Factory engine', type: 'stock', at: [1.258, .792, .0], n: [.3, 1, 0], view: { p: [1.60, 1.12, -.12], t: [1.16, .76, .0], f: 34 },
      text: 'A flat-four: two cylinders lie on each side and punch outward, away from each other. That keeps the engine low and the weight close to the road.', more: 'It has no turbo. D-4S on the cover means it can inject fuel both into the intake ports and straight into the cylinders.', rows: [['Displacement', '2.4 liters (2,387 cc)'], ['Factory rating', '228 hp, 184 lb-ft'], ['Compression', '12.5 to 1']], mod: mod() },
    manifold: { name: 'Intake manifold', kind: 'Factory part', type: 'stock', at: [1.150, .790, .205], left: true, n: [.1, 1, .3], view: { p: [1.62, 1.20, .62], t: [1.16, .73, .12], f: 36 },
      text: 'Four curved runners, one per cylinder. They carry air from the center chamber out and down to the cylinder heads on each side.', more: 'The matching pairs left and right show the boxer layout better than anything else in the bay.', rows: [['Runners', 'Four, two each side']], mod: mod() },
    intake: { name: 'Factory air intake', kind: 'Factory part', type: 'stock', at: [1.635, .732, -.235], n: [.2, 1, 0], view: { p: [2.12, 1.22, -.44], t: [1.56, .68, -.10], f: 38 },
      text: 'Air enters at the front, passes through the filter inside this box, then runs through the ribbed rubber tube to the throttle body.', more: 'The two metal clips open the box to change the filter. The large black box beside it is a resonator that shapes intake sound.', rows: [['Filter access', 'Two spring clips']], mod: mod() },
    alternator: { name: 'Alternator', kind: 'Factory part', type: 'stock', at: [1.335, .765, .148], n: [.2, 1, .1], view: { p: [1.72, 1.08, .42], t: [1.35, .69, .14], f: 32 },
      text: 'Turned by the engine’s belt, it makes the electricity that runs the car and recharges the battery.', more: 'The slots around the silver housing let cooling air through.', rows: [['Driven by', 'Accessory belt']], mod: mod() },
    oilfilter: { name: 'Oil filter', kind: 'Factory part', type: 'stock', at: [1.440, .722, -.268], n: [.1, 1, -.1], view: { p: [1.80, 1.02, -.52], t: [1.45, .67, -.28], f: 30 },
      text: 'It cleans the oil as it circulates. On this engine it stands upright at the top, so an oil change does not start underneath the car.', more: 'The yellow cap next to it is where new oil goes in. The yellow ring nearby is the dipstick.', rows: [['Position', 'Top of the engine, driver’s side']], mod: mod() },
  },
};
