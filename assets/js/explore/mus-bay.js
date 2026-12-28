// Ian's Mustang: hood and engine bay. Shapes were laid out from his own photo of this car (scripts/engine-bays).
// To add a product later, fill in the part's "mod" block. Nothing in it is shown until it has a real value:
//   mod: { brand, model, price, sponsor, links: { product, affiliate, video }, before, after, options: [] }
const V = '?v=1', A = '/assets/bay/mustang';
const mod = o => ({ brand: null, model: null, price: null, sponsor: null, links: { product: null, affiliate: null, video: null }, before: null, after: null, options: [], ...o });

export const BAY = {
  car: 'mustang', title: 'Engine bay', owner: 'Ian’s 2022 Mustang GT Premium', files: { model: A + '.glb' + V, meta: A + '.json' + V, labels: A + '-labels.webp' + V },
  // hinge line in car space, metres; angles in degrees. 46° matches the hood in Ian's photo.
  hinge: [.630, .985, 0], open: 46, over: 2.1, pop: 1.25, span: [1.64, .92], time: { open: 2.35, close: 2.15 }, rodBow: [.42, 0, 0], hide: /^Cube002_/,
  paint: { color: 0x0b63e8, metal: .35, rough: .30, bottle: [.66, .63, .50] },
  floor: (x, z) => Math.abs(z) < .97 && x > -2.4 && x < 2.36 ? (x < .60 ? 1.50 : x < .95 ? 1.24 : x < 2.0 ? 1.02 : .94) : .30,
  stage: { p: [4.7, 1.95, -3.1], t: [1.25, .95, 0], f: 30, tall: { p: [6.6, 2.7, -4.1], f: 40 } },
  views: [
    { id: 'overview', name: 'Overview', p: [3.30, 2.12, -.52], t: [1.40, .87, -.02], f: 38, tall: { p: [3.55, 2.45, -.30], t: [1.52, .84, 0], f: 58 } },
    { id: 'driver', name: 'Driver side', p: [2.20, 1.70, -1.62], t: [1.50, .82, -.14], f: 40, tall: { p: [2.35, 1.98, -1.95], f: 54 } },
    { id: 'pass', name: 'Passenger side', p: [2.20, 1.70, 1.62], t: [1.50, .82, .14], f: 40, tall: { p: [2.35, 1.98, 1.95], f: 54 } },
    { id: 'top', name: 'Top down', p: [2.46, 2.56, .001], t: [1.60, .80, 0], f: 42, tall: { p: [2.78, 2.30, .001], t: [1.60, .84, 0], f: 48 } },
    { id: 'engine', name: 'Engine', p: [2.16, 1.44, .30], t: [1.38, .86, .02], f: 38, tall: { p: [2.30, 1.62, .30], f: 52 } },
    { id: 'intake', name: 'Cold air intake', p: [2.22, 1.46, -.92], t: [1.70, .82, -.36], f: 36, tall: { p: [2.32, 1.62, -1.02], f: 50 } },
    { id: 'under', name: 'Hood underside', p: [3.00, 1.02, .42], t: [1.36, 1.46, 0], f: 48, tall: { p: [3.55, 1.02, .42], f: 62 } } ],
  parts: {
    engine: { name: '5.0L Coyote V8', kind: 'Factory engine', type: 'stock', at: [1.40, .915, .010], n: [.35, 1, 0], view: { p: [2.16, 1.44, .30], t: [1.38, .86, .02], f: 38 },
      text: 'Ford’s third-generation Coyote: an aluminum V8 with four camshafts and 32 valves, breathing without a turbo or supercharger.', more: 'You are looking at its cover. The black tubes in the two slots are the intake runners feeding each bank of cylinders.', rows: [['Displacement', '5.0 liters'], ['Factory rating', '450 hp, 410 lb-ft'], ['Fuel system', 'Port and direct injection']], mod: mod() },
    intake: { name: 'Cold air intake', kind: 'Aftermarket modification', type: 'mod', at: [1.745, .888, -.440], n: [.2, 1, 0], view: { p: [2.22, 1.46, -.92], t: [1.70, .82, -.36], f: 36 },
      text: 'An enclosed intake replaces the stock air box. The sealed housing keeps hot engine-bay air away from the filter, so the engine draws cooler air from the front of the car.', more: 'The clear window shows the pleated filter inside. From there, the black tube carries the air through a ribbed coupling to the throttle body.', rows: [['Style', 'Closed box, viewing window'], ['Replaces', 'Factory air box and tube']], mod: mod() },
    throttle: { name: 'Throttle body', kind: 'Factory part', type: 'stock', at: [1.622, .800, .010], n: [.8, .6, .1], view: { p: [2.10, 1.24, .20], t: [1.62, .77, -.01], f: 30 },
      text: 'The valve that answers the gas pedal. A motor turns the plate inside to let more or less air into the engine.', more: 'It sits just under the front edge of the cover, where the intake tube ends.', rows: [['Control', 'Electronic']], mod: mod() },
    coolant: { name: 'Coolant reservoir', kind: 'Factory part', type: 'stock', at: [1.757, .826, .205], n: [.3, 1, 0], view: { p: [2.22, 1.36, .50], t: [1.74, .78, .20], f: 34 },
      text: 'Holds spare coolant and gives it room to expand as the engine heats up. The bottle is see-through, so the level can be checked without opening it.', more: 'Never open the cap while the engine is hot. The system is under pressure.', rows: [['Cap', 'Black, front of the bay']], mod: mod() },
  },
};
