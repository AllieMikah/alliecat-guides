---
title: "NVMe SSD Health, PCIe Lanes & Thermal Throttling Guide: Reading SMART Counters with smartctl and nvme-cli"
date: "2026-12-17"
lane: "05"
slug: "nvme-ssd-smart-health-pcie-lanes-thermals-guide"
author: "AllieCat Productions"
description: "Read NVMe SSD health with smartctl and nvme-cli: SMART counters, PCIe link negotiation, thermal throttling, and copy-paste commands for Linux."
tags: ["nvme", "smartctl", "nvme-cli", "pcie", "linux", "ssd-health", "thermal-throttling"]
draft: false
categories: ["PC Build Physics"]
review_passes: 3
---

# NVMe SSD Health, PCIe Lanes & Thermal Throttling Guide: Reading SMART Counters with smartctl and nvme-cli

NVMe drives expose a rich SMART/Health Information Log, and on Linux you can read it two ways: `smartctl` from smartmontools, or `nvme smart-log` from nvme-cli. This guide walks through the counters that actually matter, how to see whether your drive negotiated the PCIe link it should have, and how thermal throttling shows up. Device paths below are generic (`/dev/nvme0`, `/dev/nvme0n1`); adapt to your own.

## Quick Copy-Paste Summary / Deliverable

```bash
# All three need root on Linux: smartctl and nvme-cli open the NVMe device
# directly, and lspci marks restricted config-space reads with
# <access denied> for normal users (lspci(8)).

# 1) Full SMART/Health dump via smartmontools
sudo smartctl -a /dev/nvme0

# 2) The SMART/Health Information Log via nvme-cli
#    (nvme smart-log is a deprecated alias for nvme log smart since nvme-cli 3.0)
sudo nvme smart-log /dev/nvme0

# 3) PCIe link capability vs current negotiated status (width and speed)
sudo lspci -vv | grep -i -A 25 "non-volatile memory"
```

In the `lspci` output, look at the `LnkCap` lines (what the device supports) and the `LnkSta` lines (what is actually negotiated right now). On endpoint devices, when the negotiated link is below the port capability, pciutils marks the `LnkSta` line `(downgraded)`. A gap between them is your smoking gun for shared-lane or slot-limitation problems.

## SMART Counter Reference Table

Fields below are the SMART/Health Information Log fields defined in the NVM Express Base Specification (Figure 210) and printed by both tools, though with different labels: `smartctl -a` prints title-case labels (`Critical Warning`, `Temperature`, `Host Read Commands`), while current `nvme-cli` (3.x `nvme log smart` / deprecated `nvme smart-log` alias) prints mostly lowercase snake_case keys (`critical_warning`, `temperature`, `host_read_commands`) plus `Data Units Read`/`Data Units Written` in title case (exact label formatting can vary slightly on older 2.x builds). Since nvme-cli 3.0, `nvme smart-log` accepts the same options and prints the same stdout output as `nvme log smart`, while also printing a deprecation warning on stderr. Sources accessed 2026-12-17.

| Counter | What it means |
|---|---|
| Critical Warning | Bitmask. Bits signal: spare space below threshold, temperature above/below threshold, NVM subsystem reliability degraded, media placed in read-only mode, volatile memory backup failure. Newer spec revisions add bits for Persistent Memory Region read-only and indeterminate personality state. Zero means no warning flags set. |
| Composite Temperature | Current composite temperature of the controller and the namespace(s) associated with that controller. The raw log stores it in Kelvin; `smartctl` prints it as `Temperature:` in Celsius, and `nvme smart-log` prints Celsius plus Kelvin and Fahrenheit. How the value is computed is implementation specific and may not represent the actual temperature of any physical point in the subsystem. |
| Available Spare | Normalized percentage (0% to 100%) of the remaining spare capacity available. |
| Available Spare Threshold | The spare-space percentage at which the drive considers spare space depleted. |
| Percentage Used | Vendor-specific estimate of the percentage of NVM subsystem life used. A value of 100 means the estimated endurance has been consumed, which may not indicate a failure; the value is allowed to exceed 100 (percentages greater than 254 are reported as 255). |
| Data Units Read / Written | Data moved, reported in thousands: a counter value of 1 corresponds to 1,000 units of 512 bytes (512,000 bytes per data unit). |
| Host Read/Write Commands | Count of read and write commands completed by the controller (`smartctl` prints these as two separate lines, `Host Read Commands` and `Host Write Commands`). |
| Controller Busy Time | Minutes the controller spent busy serving commands. |
| Power Cycles / Power On Hours | Lifecycle counters: how many times the drive powered up and total powered-on hours. Power On Hours may not include time the controller was powered in a non-operational power state. |
| Unsafe Shutdowns | Shutdowns that occurred without a proper shutdown notification to the drive. The NVMe 2.x specification renamed this field to Unexpected Power Losses; the tools still print the `Unsafe Shutdowns` label. |
| Media and Data Integrity Errors | Occurrences where the controller detected an unrecovered data integrity error, such as uncorrectable ECC, CRC checksum failure, or LBA tag mismatch. |
| Error Information Log Entries | Number of Error Information Log Entries over the life of the controller. The log contents themselves are not preserved across power cycles or controller resets, but this counter is. |

Both tools also print additional fields not listed here: warning and critical composite temperature time, up to eight temperature sensors, and thermal management transition counters; `nvme smart-log` adds endurance group critical warning summary, informative warning, operational lifetime energy consumed, and interval power measurement type.

PCIe link note: `LnkCap` lists the maximum link speed and width the device supports; `LnkSta` lists the speed and width actually negotiated. PCIe Gen3 runs at 8 GT/s per lane, Gen4 at 16 GT/s, Gen5 at 32 GT/s, so a Gen4 x4 link and a Gen3 x4 link are very different real-world bandwidths even though both say "x4".

## Documented facts vs practical convention

Documented (from the sources cited at the end): the SMART/Health Information Log fields and their meanings per the NVM Express Base Specification, the `smartctl` and `nvme smart-log` interfaces per smartmontools and nvme-cli, and PCIe link capability/status reporting via `lspci` per its man page and the pciutils source.

Practical PC maintenance convention, not an NVMe specification requirement: checking which M.2 slot you are physically using, adding heatsinks or airflow, and re-checking `LnkSta` after moving a drive between slots. Motherboards share PCIe lanes between M.2 slots, chipset links, and other slots, and which slots run at which width or generation varies by board. Your motherboard manual is the authority for slot topology; the counters above only tell you the result.

## Common Failure Modes & Practical Fixes

| Failure mode | How it shows up | Practical fix | Source |
|---|---|---|---|
| M.2 slot running at x2 or Gen3 due to shared motherboard lanes | `lspci -vv` shows `LnkSta` width or speed below `LnkCap` | Move the drive to a CPU-attached M.2 slot or free the shared lanes; consult the motherboard manual for slot topology | This guide (practical convention); `lspci` PCIe inspection per lspci(8) / pciutils |
| Sustained-write thermal throttling without airflow/heatsink | Temperature climbs during long writes, then throughput drops even though the drive is otherwise healthy | Add a heatsink or case airflow; monitor `temperature` with `smartctl -a /dev/nvme0` or `nvme smart-log /dev/nvme0` during the workload | This guide; NVMe thermal management behavior per NVM Express specifications |
| Misreading Percentage Used above 100 vs Media Errors | `percentage_used` exceeds 100 while `media_errors` stays 0 | These measure different things: Percentage Used is an endurance estimate that can pass 100; Media and Data Integrity Errors count actual uncorrectable errors. Judge health from both plus Critical Warning, not one number | This guide |
| Non-zero Critical Warning bitmask | `critical_warning` is not 0 | Decode the bits: spare below threshold, temperature threshold crossed, reliability degraded, read-only mode, or volatile backup failure; act on the specific bit, not the whole number | This guide (NVMe log definition) |

## Sources (accessed 2026-12-17)

- NVM Express Base Specification, Revision 2.3 (SMART / Health Information Log, Figure 210): https://nvmexpress.org/wp-content/uploads/NVM-Express-Base-Specification-Revision-2.3-2025.08.01-Ratified.pdf
- NVM Express specifications overview: https://nvmexpress.org/specifications/
- smartmontools NVMe support (incl. sample `smartctl -a` output): https://www.smartmontools.org/wiki/NVMe_Support
- nvme-cli (incl. `nvme log smart` man page): https://github.com/linux-nvme/nvme-cli
- lspci(8) man page: https://man7.org/linux/man-pages/man8/lspci.8.html
- Linux kernel PCIe Port Bus Driver howto (Port Bus Driver internals; not lspci): https://docs.kernel.org/PCI/pciebus-howto.html
- PCI Utilities (pciutils) home: https://mj.ucw.cz/sw/pciutils/

*Published by AllieCat Productions (online digital publishing & tools).*
