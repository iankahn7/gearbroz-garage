// Everything specific to the Classic Honda demo lives here. The garage itself is reused from the live site.
// Vehicle facts and price below are as listed on classichondaofmidland.com on Dec 16, 2026.
import FACTS from './_facts.json';

const LISTING = 'https://classichondaofmidland.com/for-sale/honda-civic-type-r-midland-tx/2026-honda-civic-type-r-jhmfl5g40tx004406';
const INVENTORY = 'https://classichondaofmidland.com/sale/honda-civic-type-r-midland-tx';
const TEST_DRIVE = 'https://classichondaofmidland.com/schedule-test-drive';
const QUOTE = 'https://classichondaofmidland.com/quick-quote';

// Identifies this vehicle in every analytics event.
export const SHOWROOM = { id: 'classic-honda-midland', vehicle: '2026 Honda Civic Type R', stock: 'TX004406', vin: 'JHMFL5G40TX004406', campaign: 'type_r_tx004406' };
export const LINKS = { LISTING, INVENTORY, TEST_DRIVE, QUOTE };

export const BRAND = {
  name: 'Classic Honda of Midland',
  tagline: 'Type R showroom · concept',
  pageTitle: 'Classic Honda of Midland · Type R showroom (private demo)',
  disclosure: 'Unofficial demonstration. Representative 3D model, not the actual vehicle. Not affiliated with or endorsed by Classic Honda of Midland or American Honda Motor Co., Inc. Concept by GEAR BROZ.',
  credits: '3D model: <a href="https://sketchfab.com/3d-models/2025-honda-civic-type-r-af33495c63524621aa39415441881784" target="_blank" rel="noopener">“2025 Honda Civic Type R”</a> by Bobby the TCF and FSP and TCS and SML fan, licensed <a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener">CC BY 4.0</a>. Modified by GEAR BROZ (paint, materials, optimization). Lighting: <a href="https://polyhaven.com/a/studio_small_09" target="_blank" rel="noopener">Poly Haven</a> (CC0). Honda and Civic Type R are trademarks of their owners.',
};

export const SCENE = {
  wallTitle: 'CLASSIC HONDA OF MIDLAND',
  wallSub: 'TYPE R SHOWROOM',
  wallLogo: null,
  // Camera [position, target]. On phones the target sits low so the car rides above the price panel.
  cams: { landscape: [[6.4, 1.2, 4.9], [-0.1, 0.58, 0]], portrait: [[9.4, 2.3, 8.0], [-0.1, -0.55, 0]] },
  cars: {
    civic: {
      url: '/assets/showroom/honda/civic-type-r.glb',
      loading: 'Rolling in the Type R',
      at: [0, 0],
      facts: FACTS.facts,
      dress: FACTS.dress,
    },
  },
  data: {
    contactEmail: '',
    cars: {
      civic: {
        name: 'Civic Type R',
        owner: '2026 Honda · Boost Blue Pearl',
        specs: [
          ['Engine', '2.0L turbo I-4 · 315 hp'],
          ['Transmission', '6-speed manual · FWD'],
          ['Interior', 'Red/Black'],
          ['MPG (EPA est.)', '22 city / 28 hwy'],
          ['MSRP', '$49,145'],
          ['Listed price', '$54,145'],
        ],
        ctas: [
          { label: 'Request a test drive', url: TEST_DRIVE, primary: true, cta: 'test_drive' },
          { label: 'Check availability', url: QUOTE, cta: 'availability' },
          { label: 'See full listing', url: LISTING, cta: 'listing' },
          { label: 'View inventory', url: INVENTORY, cta: 'inventory' },
        ],
        note: 'Stock TX004406. Price as listed Dec 16, 2026, excluding tax, title and registration. Confirm availability and pricing with the dealership.',
        listing: LISTING,
        parts: [
          { id: 'exterior', anchor: 'exterior', label: 'Paint', verified: true, title: 'Boost Blue Pearl', details: 'Exterior color of this Type R, with a Red/Black interior. Auto high-beam headlights.' },
          { id: 'engine', anchor: 'engine', label: 'Engine', verified: true, title: '2.0L turbo · 315 hp', details: 'Turbocharged DOHC 16-valve inline-4 with a 6-speed manual and front-wheel drive. EPA est. 22 city / 28 highway.' },
          { id: 'wheels', anchor: 'wheel', label: 'Wheels', verified: true, title: '19" matte black alloys', details: 'Matte black 19-inch alloy wheels.' },
          { id: 'handling', anchor: 'suspension', label: 'Handling', verified: true, title: 'Adaptive suspension', details: 'Adaptive suspension and speed-sensing steering.' },
          { id: 'interior', anchor: 'interior', label: 'Interior', verified: true, title: 'Cabin, tech & safety', details: 'Sport seats with suede-effect fabric, 12-speaker Bose audio, navigation with Apple CarPlay and Android Auto. Blind spot monitoring, rear camera, collision mitigation braking and adaptive cruise control.' },
        ],
      },
    },
  },
};
