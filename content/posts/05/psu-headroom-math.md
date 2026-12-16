---
title: "PSU Headroom Math: The Exact Wattage Your GPU+CPU Combo Needs (With Calculator)"
date: "2026-12-16"
lane: "05"
slug: "psu-headroom-math"
author: "AllieCat Productions"
description: "Size any PSU with real math: sustained-load formula, Intel ATX 3.x transient tables, 80 PLUS load points, and 12V-2x6 cable guidance for PCIe 5.0 builds."
tags: ["psu", "power-supply", "atx-3-1", "pc-build", "80-plus"]
draft: false
categories: ["PC Build Physics"]
review_passes: 3
---

# PSU Headroom Math: The Exact Wattage Your GPU+CPU Combo Needs (With Calculator)

## Quick Copy-Paste Summary / Deliverable

**Sizing formula**

```text
Sustained draw (W) = GPU board power + CPU max turbo power + platform overhead
Platform overhead  = ~75-100 W (motherboard + RAM + storage + fans)
PSU size (W)       = sustained draw x 1.4 to x 1.6, rounded up to the next standard size
```

**Intel ATX 3.0 power-excursion requirements (Table 3-3, percent of rated wattage)**

| Excursion duration | Allowed voltage dip | Rated <=450 W, no 12V-2x6 | Rated >450 W, with 12V-2x6 |
| --- | --- | --- | --- |
| 100 microseconds | 5% | 150% | 200% |
| 1 ms | 8% | 145% | 180% |
| 10 ms | 12.5% | 135% | 160% |
| 100 ms | 25% | 110% | 120% |
| Sustained | — | 100% | 100% |

Source: Intel ATX Version 3.0 Multi-Rail Desktop Platform PSU Design Guide, "PSU Power Excursion": https://edc.intel.com/content/www/us/en/design/ipla/software-development-platforms/client/platforms/alder-lake-desktop/atx-version-3-0-multi-rail-desktop-platform-power-supply-design-guide/2.1a/psu-power-excursion/ (accessed 2026-12-16).

**Worked examples**

| Combo | GPU | CPU turbo | Overhead | Sustained | x1.4 | x1.6 | Recommended band |
| --- | --- | --- | --- | --- | --- | --- | --- |
| RTX 5090 + i9-14900K | 575 W | 253 W | 100 W | 928 W | 1,300 W | 1,485 W | 1300-1500 W |
| RTX 4090 + i9-14900K | 450 W | 253 W | 100 W | 803 W | 1,124 W | 1,285 W | 1200-1300 W |
| RTX 3090 + Ryzen 9 7950X | 350 W | 170 W | 90 W | 610 W | 854 W | 976 W | 850-1000 W |
| RX 7900 XTX + Ryzen 9 7950X | 355 W | 170 W | 90 W | 615 W | 861 W | 984 W | 850-1000 W |

## Exact Configuration / Step-by-Step Walkthrough

**Step 1 — Pull GPU board power from the vendor page.**

- NVIDIA lists RTX 5090 at 575 W and RTX 4090 at 450 W on its GeForce comparison page: https://www.nvidia.com/en-us/geforce/graphics-cards/compare/ (accessed 2026-12-16).
- NVIDIA's 30-series page lists RTX 3090 "Graphics Card Power" at 350 W and pairs each card with a "Required System Power" row; read against the 3090 column that row gives 750 W (column-order read — treat as approximate): https://www.nvidia.com/en-us/geforce/graphics-cards/30-series/ (accessed 2026-12-16).
- AMD lists RX 7900 XTX "Typical Board Power" at 355 W with an 800 W minimum PSU recommendation: https://www.amd.com/en/products/graphics/desktops/radeon/7000-series/amd-radeon-rx-7900xtx.html (accessed 2026-12-16).

**Step 2 — Use the CPU's max turbo power, not base TDP.**

- Intel Core i9-14900K: 125 W Processor Base Power, 253 W Maximum Turbo Power (Intel ARK SKU 236773): https://www.intel.com/content/www/us/en/products/sku/236773/intel-core-i9-processor-14900k-36m-cache-up-to-6-00-ghz/specifications.html (accessed 2026-12-16).
- AMD Ryzen 9 7950X: default TDP 170 W: https://www.amd.com/en/products/processors/desktops/ryzen/7000-series/amd-ryzen-9-7950x.html (accessed 2026-12-16).

**Step 3 — Add platform overhead.** Motherboard + RAM + NVMe drives + fans land around 75-100 W for a typical desktop build. Add more for exotic cooling loops or lots of drives.

**Step 4 — Apply the 1.4-1.6 multiplier and round up.** Sustained 928 W → 1,300-1,485 W → buy in the 1300-1500 W band. The multiplier keeps sustained heavy load in the 50-70% range where certified PSUs sit near their efficiency peak, and leaves room for the excursion classes in Table 3-3.

**Step 5 — Cross-check vendor minimums.** NVIDIA's 750 W required-system figure for the 3090 tier and AMD's 800 W minimum for the XTX both sit below the formula's x1.4 result. That is the point: vendor minimums are floors, not targets.

## 80 PLUS: Where the Efficiency Sweet Spot Sits

The program itself positions Gold as "Optimal efficiency for home & office desktop computing" and Titanium as "Premium efficiency for servers, workstations & gaming" (https://80plus.com/, accessed 2026-12-16). Its Top 10 list covers "115V internal power supplies" — the category that applies to desktop builds. A Ruby tier now sits above Titanium, positioned for AI data centers and high-performance computing (same source).

80 PLUS 115V internal non-redundant efficiency ratings (paired with test protocol Rev 6.8):

| Tier | 10% load | 20% load | 50% load | 100% load |
| --- | --- | --- | --- | --- |
| Gold (115V internal) | — | >=87% | >=90% | >=87% |
| Platinum | — | >=90% | >=92% | >=89% |
| Titanium | >=90% | >=92% | >=94% | >=90% |

Protocol document: https://80plus.com/80plus/sites/80plus/files/2026-12/Power%20Supply_Energy%20Efficiency_Test%20Protocol_Rev%206.8.pdf (linked from the homepage; accessed 2026-12-16). Note: direct 80plus.com fetches returned a Cloudflare 522 error page / timed out on 2026-12-16, so the Rev 6.8 PDF was fetched via the program's CLEAResult mirror (https://www.clearesult.com/80plus/resources, accessed 2026-12-16); the load-point percentages above were cross-checked against the program's published 115V internal non-redundant ratings table on the same mirror.

Practical read: a PSU sized at sustained x1.4-1.6 sits near 50-70% load during heavy gaming, close to the efficiency peak for Gold and Platinum. Titanium's extra 10%-load point is what matters for machines that spend most of their life idle.

## ATX 2.x vs 3.0/3.1 and the 12V-2x6 Cable

- **ATX 3.0/3.1** PSUs add native 12VHPWR/12V-2x6 outputs plus formal excursion ratings: a unit rated above 450 W with 12V-2x6 must hold 200% of rated wattage for 100 microseconds within a 5% voltage dip (Table 3-3 above). **ATX 2.x** PSUs have no formal excursion spec — compensate with raw oversizing (lean toward the x1.6 end).
- **SENSE0 & SENSE1** sideband signals are required on both the PSU and the add-in card; they communicate the maximum 12 V power the cable path can deliver. Four levels — 600, 450, 300, 150 W — are configured via Table 3-6. PCIe CEM 5.1 names them "Connector Initial Permitted Power" and "Connector Maximum Permitted Power". A 0-ohm short between SENSE0 and SENSE1 at the cable plug configures the 150 W sustained level; on non-modular PSUs the pins may be jumpered inside the plug body or internally. Source: https://edc.intel.com/content/www/us/en/design/ipla/software-development-platforms/client/platforms/alder-lake-desktop/atx-version-3-0-multi-rail-desktop-platform-power-supply-design-guide/2.1a/sense0-amp-sense1-required/ (accessed 2026-12-16).
- **12V-2x6** is the revised 12VHPWR connector: in the PCB header the power pins are lengthened and the sideband (sense) pins shortened, so the sense pins connect last -- after the power pins are seated -- and break first, before the power pins unplug. A half-seated plug leaves SENSE0/SENSE1 in the Open-Open state, which PCIe CEM 5.1 cards read as the 0 W configuration and refuse to draw power through the cable until the plug is fully seated. Source: Intel ATX 3.1 PSU Design Guide (doc 336521 Rev 2.1a), "Special Note on 12V-2x6 vs. 12VHPWR connectors": https://cdrdv2-public.intel.com/336521/336521_Rev2p1a.pdf (accessed 2026-12-16). Seat the plug until it clicks, keep a straight cable run for a few centimeters before any bend, and re-check seating after the first few heat cycles.

## Common Failure Modes & Practical Fixes

1. **Shutdown under gaming spikes on an ATX 2.x unit.** GPU excursions trip over-current protection. Fix: size to sustained x1.4-1.6 and prefer an ATX 3.x unit whose excursion table covers the 150-200% band.
2. **Melted 12VHPWR/12V-2x6 connector.** Causes: partially seated plug, sharp bend right at the plug, stacked adapters. Fix: seat until click, keep a straight run before the bend, avoid daisy-chaining extensions.
3. **Undersizing with CPU base power.** The 14900K pulls 253 W at turbo, not 125 W at base. Fix: put Maximum Turbo Power into the formula.
4. **Idle inefficiency on an oversized unit.** A Gold PSU has no rated 10%-load point; Titanium does. Fix: for idle-heavy machines, favor Titanium or verify the low-load figure before buying.
5. **Multi-rail 12 V current limits.** Older multi-rail units can trip per-rail limits while total wattage looks fine. Fix: check combined 12 V output, not just the headline number.

## Downloadable Kit / Next Steps

- Copy the formula block into a spreadsheet with columns: GPU W, CPU turbo W, overhead W, sustained, x1.4, x1.6, chosen PSU.
- Next steps: look up your exact CPU on Intel ARK or AMD's spec page, drop its Maximum Turbo Power into the worksheet, then sanity-check the result against the GPU vendor's minimum-PSU recommendation before you buy.

*Published by AllieCat Productions (online digital publishing & tools).*
