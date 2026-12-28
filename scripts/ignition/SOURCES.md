# Where the ignition numbers come from

| What | Value | Basis |
|---|---|---|
| Mustang cold start | flash to about 1,800, then about 1,200 rpm | Owner reports on Mustang forums; not measured on Ian's car |
| Mustang warm idle | 700 rpm | Owner reports 650 to 725 |
| Mustang limit in Park | 4,500 rpm | Owner reports of 4,500 (2018 GT, 10-speed) and 4,500 to 5,000 (2024) |
| Mustang redline | 7,500 rpm | Factory tachometer |
| BRZ cold idle | about 1,700 falling to under 1,000 rpm | Owner reports for Subaru direct-injection flat fours |
| BRZ limit standing still | 7,000 rpm | Subaru's published redline. No separate standing limit was found |
| How fast each engine revs and falls | sim.js `A`, `B0`, `B1` | Chosen by feel to match typical behaviour. Not measured |
| Cold rev limit | 2,600 and 3,000 rpm rising with temperature | Our own rule for the page, not a factory limit |
| Warm-up | seven times faster than life | Page setting |
| Vapour | water-saturation physics at 84 kPa | Standard formulas; droplet size and plume growth tuned by eye |
| Exhaust tip positions | cars.js | Measured on the garage 3D models |

To check on the real cars: every idle and start number above, from a video of the tachometer during a cold start.
