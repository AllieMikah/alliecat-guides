---
title: "NVMe & SSD Benchmarking with fio: Sequential Throughput, Random 4K IOPS, Queue Depth & Safe Test Files"
date: "2026-12-17"
lane: "05"
slug: "fio-nvme-ssd-benchmarking-iops-queue-depth-guide"
author: "AllieCat Productions"
description: "Benchmark NVMe and SSDs with fio: sequential throughput, random 4K IOPS, queue depth tuning, safe test files, and copy-paste commands on Linux."
tags: ["fio", "nvme", "ssd", "benchmarking", "iops", "queue-depth", "linux", "storage"]
draft: false
categories: ["PC Build Physics"]
review_passes: 3
---

# NVMe & SSD Benchmarking with fio: Sequential Throughput, Random 4K IOPS, Queue Depth & Safe Test Files

fio is the standard way to measure what an NVMe drive or SATA SSD actually does: sequential bandwidth in MiB/s, random 4K IOPS, and how both scale with queue depth. This guide gives you three copy-paste commands that hit a safe test file, a reference table of the options that matter, and the failure modes that make benchmark numbers lie to you.

**Data safety warning:** always benchmark against a regular test file (for example `--filename=./fio-test.bin`, run from a directory on the target SSD mount), never directly against a raw block device like `/dev/nvme0n1`. Writing to a raw device blows away whatever filesystem or partition table lives on it. A test file is recoverable with one `rm`; a clobbered device is not. fio also ships a documented `--readonly` option: "Turn on safety read-only checks, preventing writes and trims. The --readonly option is an extra safety guard to prevent users from accidentally starting a write or trim workload when that is not desired." Add it as an extra precaution when you want the run locked to read-only workloads.

## Quick Copy-Paste Summary / Deliverable

Run all three commands from a directory on the target NVMe mount (for example `cd /mnt/nvme-test`) so the test file lands on the drive you are benchmarking -- not on `/tmp`, which is often tmpfs RAM on many distros (see the failure modes below).

```bash
# 1) Sequential read throughput -- 1 MiB blocks, queue depth 1
fio --name=seqread --filename=./fio-test.bin --rw=read --bs=1m \
    --ioengine=libaio --direct=1 --iodepth=1 \
    --size=4g --runtime=60 --time_based --group_reporting

# 2) Random 4K reads at queue depth 1 -- the classic latency-style IOPS number
fio --name=randread-q1 --filename=./fio-test.bin --rw=randread --bs=4k \
    --ioengine=libaio --direct=1 --iodepth=1 --numjobs=1 \
    --size=4g --runtime=60 --time_based --group_reporting

# 3) Random 4K reads at queue depth 32 -- what modern NVMe drives are rated for
fio --name=randread-q32 --filename=./fio-test.bin --rw=randread --bs=4k \
    --ioengine=libaio --direct=1 --iodepth=32 --numjobs=4 \
    --size=4g --runtime=60 --time_based --group_reporting

# Cleanup when done (the test file is just a regular file)
rm ./fio-test.bin
```

Engine scoping, Linux vs Windows: `libaio` and `io_uring` are Linux-only engines, so these commands are written for Linux, where `libaio` is the native asynchronous engine and `--iodepth` genuinely queues I/O. On Windows the default engine is not `psync` (fio docs: psync is the "Default on all supported operating systems except for Windows"), and the docs note that on Windows the synchronous ioengines do not support direct I/O -- so on Windows expect buffered behavior unless you pick an engine that supports it. The `numjobs=4` in the Q32 command is a practical convention for driving several worker threads at once, not a fio requirement.

## Option Reference (verbatim from the fio docs)

| Option | Documented meaning (fio docs, accessed 2026-12-17) | Practical note |
|---|---|---|
| `ioengine` | "I/O engines define how the job issues I/O to the file." `psync` is "Basic pread(2) or pwrite(2) I/O. Default on all supported operating systems except for Windows." `io_uring` is "Fast Linux native asynchronous I/O. Supports async IO for both direct and buffered IO." `libaio` is "Linux native asynchronous I/O." | Pick an async engine (`libaio` or `io_uring`) whenever you want `iodepth` above 1 to genuinely queue. |
| `direct` | "If value is true, use non-buffered I/O. This is usually O_DIRECT." Default is false. "On Windows the synchronous ioengines don't support direct I/O." | `--direct=1` is what stops the page cache from inflating your numbers. |
| `rw` | "Type of I/O pattern. Accepted values are: read Sequential reads. write Sequential writes. ... randread Random reads. randwrite Random writes. ... randrw Random mixed reads and writes." | Use `read`/`write` for throughput tests, `randread`/`randwrite`/`randrw` for IOPS and latency-style tests. |
| `bs` | "The block size in bytes used for I/O units. Default: 4096." Suffix syntax is documented under Parameter types: the docs give "bs=256k means 256k for reads, writes and trims." and note that with the default `kb_base=1024`, "For example, 4k means 4096". | 4k matches typical random-workload block sizes; 1m exposes sequential streaming bandwidth. |
| `iodepth` | "Number of I/O units to keep in flight against the file. Note that increasing iodepth beyond 1 will not affect synchronous ioengines (except for small degrees when verify_async is in use)." | Q1 vs Q32 is the standard NVMe comparison: Q1 shows per-command latency behavior, Q32 shows what the drive sustains under load. |
| `numjobs` | "Create the specified number of clones of this job. Each clone of job is spawned as an independent thread or process." "Each thread is reported separately; to see statistics for all clones as a whole, use group_reporting." | `numjobs` scales worker count; pair it with `group_reporting` to get one aggregate result. |
| `size` | "size=int[%\|z] -- The total size of file I/O for each thread of this job. Fio will run until this many bytes has been transferred..." | Set `size` comfortably larger than a few GiB so you are testing the drive, not a burst that fits in memory. |
| `runtime` | "Limit runtime. The test will run until it completes the configured I/O workload or until it has run for this specified amount of time, whichever occurs first." "When the unit is omitted, the value is interpreted in seconds." | Use `runtime` with `time_based` for fixed-duration tests. |
| `time_based` | "If set, fio will run for the duration of the runtime specified even if the file(s) are completely read or written." | Keeps the job running for the full `runtime` instead of stopping when `size` is consumed. |
| `group_reporting` | "It may sometimes be interesting to display statistics for groups of jobs as a whole instead of for each individual job. This is especially true if numjobs is used." "If not given, all jobs in a file will be part of the same reporting group, unless separated by a stonewall." | With `numjobs` above 1, this gives you the combined number instead of per-thread lines. |
| `filename` | "Fio normally makes up a filename based on the job name, thread number, and file number... If you want to share files between threads in a job or several jobs with fixed file paths, specify a filename for each of them..." | Pinning `--filename=./fio-test.bin` makes all three commands reuse one test file. |

## Exact Configuration / Step-by-Step Walkthrough

1. Install fio from your distribution's package manager (`apt install fio`, `dnf install fio`, etc.). On Linux you get the `libaio` and `io_uring` engines with it.
2. Run the sequential read command first, from a directory on the target NVMe mount. fio creates `./fio-test.bin` at 4 GiB on the first run. In the output, look at the `read:` line: `IOPS` and `bw` (bandwidth) are the numbers that matter for sequential throughput.
3. Run the random-4K Q1 command. This is the single-command-depth random read IOPS figure -- it reflects real-world single-thread/OS responsiveness. As a practical storage convention, NVMe spec sheets headline high-queue-depth (Q32+) random 4K IOPS rather than Q1, so expect a much lower IOPS figure here than at Q32 on NVMe.
4. Run the random-4K Q32 command with `numjobs=4` (a practical convention for fan-out, not a fio requirement). This shows how many IOPS the drive sustains when several commands are in flight across four worker threads.
5. Compare: sequential `bw` should be in the hundreds to thousands of MiB/s on decent NVMe; Q1 random 4K IOPS and Q32 random 4K IOPS tell you the latency-bound and load-bound halves of the drive's behavior.
6. Clean up with `rm ./fio-test.bin` when you are done. If you want a bigger test file, raise `--size` (and make sure the filesystem has room for it).

## Common Failure Modes & Practical Fixes

- **`/tmp` is often tmpfs (RAM), not your SSD.** On many Linux distros (Fedora, Arch, and various systemd-based setups) `/tmp` is mounted as tmpfs, so a test file there benchmarks RAM instead of the NVMe drive. On mainline kernels older than 6.6 (distro backports may differ), tmpfs also lacked O_DIRECT support, so `--direct=1` against a tmpfs file fails outright with `EINVAL`; mainline Linux 6.6 added O_DIRECT support to tmpfs, so on newer kernels the flag works -- but the numbers still reflect RAM speed. Fix: run the commands from a directory on the target NVMe mount (for example `cd /mnt/nvme-test`) and keep the test file there, e.g. `--filename=./fio-test.bin`.
- **Page-cache inflation without `--direct=1`.** Without direct I/O, reads can be served from RAM and your "SSD benchmark" becomes a memory-speed test. Fix: always pass `--direct=1` on Linux.
- **Sync engine ignoring `--iodepth`.** The docs are explicit: "increasing iodepth beyond 1 will not affect synchronous ioengines." Fix: use `libaio` or `io_uring` when testing queue depth.
- **Missing `--group_reporting` with `numjobs`.** You get one line per thread and no combined figure, which makes multi-job runs hard to read. Fix: add `--group_reporting`.
- **Accidental raw-device targeting.** Pointing `--filename` at `/dev/nvme0n1` and writing destroys the filesystem on that device. Fix: benchmark a regular test file like `./fio-test.bin` and keep the device path for read-only tests only when you know the device holds nothing you need.
- **`runtime` without `time_based`.** The job stops as soon as `size` bytes are transferred, so a short run can end early and skew averages. Fix: set both `--runtime` and `--time_based` for fixed-duration tests.
- **Test file smaller than your workload.** If `size` is tiny and the engine is buffered, results reflect cache behavior more than the drive. Fix: raise `--size` and keep `--direct=1`.

## Sources

- fio documentation -- https://fio.readthedocs.io/en/latest/fio_doc.html (accessed 2026-12-17)

*Published by AllieCat Productions (online digital publishing & tools).*
