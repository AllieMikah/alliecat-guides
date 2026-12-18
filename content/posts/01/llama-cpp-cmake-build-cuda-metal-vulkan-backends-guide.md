---
title: "llama.cpp CMake Build Guide: CPU, CUDA, Metal, Vulkan and ROCm Backends from Source"
date: "2026-12-17"
lane: "01"
slug: "llama-cpp-cmake-build-cuda-metal-vulkan-backends-guide"
author: "AllieCat Productions"
description: "Build llama.cpp from source with CMake: CPU and BLAS flags, CUDA architecture overrides, Metal on macOS, Vulkan, and ROCm/HIP with exact commands."
tags: ["llama.cpp", "cmake", "cuda", "metal", "vulkan", "rocm"]
draft: false
categories: ["Local AI Hardware"]
review_passes: 3
---

# llama.cpp CMake Build Guide: CPU, CUDA, Metal, Vulkan and ROCm Backends from Source

Building llama.cpp from source comes down to one CMake configure call and one build
call, and the hardware backend you get is decided by the flags you pass at configure
time. This guide walks the documented backends in order: plain CPU, BLAS acceleration,
NVIDIA CUDA, Apple Metal, Vulkan, and AMD ROCm/HIP, with the exact commands and options
from the official build documentation. For a per-backend operation support matrix, the
companion GGML Operations document lists which operations each backend implements; as of
2026-12-17, its support matrix columns cover BLAS, CANN, CPU, CUDA, ET, HRX, HTP, MTL,
OPENVINO, OpenCL, SYCL, Vulkan, WebGPU, ZenDNN, and zDNN.

## The Standard CPU Build

The baseline build needs no backend flags at all:

```bash
cmake -B build
cmake --build build --config Release
```

From the build notes:

- "For faster compilation, add the `-j` argument to run multiple jobs in parallel, or use a generator that does this automatically such as Ninja." For example, `cmake --build build --config Release -j 8` runs 8 jobs in parallel.
- For faster repeated compilation, install ccache.
- Debug builds come in two cases. Single-config generators (like the default Unix Makefiles, which just ignore the `--config` flag):

```bash
cmake -B build -DCMAKE_BUILD_TYPE=Debug
cmake --build build
```

Multi-config generators (with `-G` set to Visual Studio, Xcode, and so on):

```bash
cmake -B build -G "Xcode"
cmake --build build --config Debug
```

- "For static builds, add `-DBUILD_SHARED_LIBS=OFF`:"

```bash
cmake -B build -DBUILD_SHARED_LIBS=OFF
cmake --build build --config Release
```

## BLAS Acceleration

"Building the program with BLAS support may lead to some performance improvements in prompt processing using batch sizes higher than 32 (the default is 512). Using BLAS doesn't affect the generation performance."

- The Accelerate Framework "is only available on Mac PCs and it's enabled by default. You can just build using the normal instructions."
- OpenBLAS "provides BLAS acceleration using only the CPU." On Linux, after making sure OpenBLAS is installed:

```bash
cmake -B build -DGGML_BLAS=ON -DGGML_BLAS_VENDOR=OpenBLAS
cmake --build build --config Release
```

- BLIS, AMD AOCL-BLAS, and Intel oneMKL are the other documented implementations; the vendor is selected with `-DGGML_BLAS_VENDOR`.

Native versus portable builds: "By default llama.cpp will be built for the hardware that is connected to the system at that time." Pass `-DGGML_NATIVE=OFF` when you need a portable binary. For CUDA, the docs note that "The resulting binary should run on all CUDA GPUs with optimal performance, though some just-in-time compilation may be required."

## NVIDIA CUDA Backend

Install the CUDA toolkit first, then configure with the backend flag:

```bash
cmake -B build -DGGML_CUDA=ON
cmake --build build --config Release
```

For a build covering all CUDA GPUs, disable the native flag:

```bash
cmake -B build -DGGML_CUDA=ON -DGGML_NATIVE=OFF
```

If `nvcc` cannot detect your GPU, you may get a compile warning such as:

```text
nvcc warning : Cannot find valid GPU for '-arch=native', default arch is used
```

Rather than falling back to a large, slow non-native build, you can explicitly list the
architectures you want. Take the Compute Capability of your NVIDIA devices, then:

```bash
cmake -B build -DGGML_CUDA=ON -DCMAKE_CUDA_ARCHITECTURES="86;89"
```

Unified memory lets the driver swap to system RAM instead of crashing when VRAM is
exhausted. "The environment variable `GGML_CUDA_ENABLE_UNIFIED_MEMORY=1` can be used to
enable unified memory in Linux. This allows swapping to system RAM instead of crashing
when the GPU VRAM is exhausted. In Windows this setting is available in the NVIDIA
control panel as `System Memory Fallback`."

Four compilation options tune CUDA performance:

| Option | Legal values | Default | What it does |
|--------|--------------|---------|--------------|
| GGML_CUDA_FORCE_MMQ | Boolean | false | Forces custom matrix multiplication kernels for quantized models instead of FP16 cuBLAS even without int8 tensor core support (affects V100, CDNA and RDNA3+); worse speed for large batch sizes, lower VRAM consumption. |
| GGML_CUDA_FORCE_CUBLAS | Boolean | false | Forces FP16 cuBLAS instead of the custom kernels; memory use will be higher and there may be issues with numerical overflows (except for V100, CDNA and RDNA4, which use FP32 compute type by default). |
| GGML_CUDA_FA_QUANTS | `all` or `type_K-type_V` list | q4_0-q4_0;q8_0-q8_0;f16-f16;bf16-bf16 | Selects which K/V type combinations compile the FlashAttention CUDA kernels; `all` compiles every combination but takes much longer. A `;`-separated list of `type_K-type_V` pairs; f16-f16 is always compiled. |
| GGML_CUDA_FA_ALL_QUANTS | Boolean | false | Deprecated alias for `GGML_CUDA_FA_QUANTS=all`. |

Runtime environment variables adjust behavior without recompiling. Use
`CUDA_VISIBLE_DEVICES` to hide devices:

```bash
CUDA_VISIBLE_DEVICES="-0" ./build/bin/llama-server --model /srv/models/llama.gguf
```

`CUDA_SCALE_LAUNCH_QUEUES` controls the size of CUDA's command buffer; setting it to
`4x` is called out as particularly beneficial for multi-GPU setups with pipeline
parallelism, improving prompt processing throughput.
`GGML_CUDA_CUBLAS_COMPUTE_TYPE` overrides the default speed-optimized cuBLAS compute
types with legal values `auto`, `f16`, `fp16`, `bf16`, `f32`, `fp32`.
`GGML_CUDA_MMQ_PREC` overrides the activation precision requested for NVFP4 and MXFP4
matrix multiplications, with supported values `auto`, `q8`, `q4`.

## Apple Silicon Metal Backend

"On MacOS, Metal is enabled by default. Using Metal makes the computation run on the
GPU." No extra flag is needed for a normal macOS build. "To disable the Metal build at
compile time use the `-DGGML_METAL=OFF` cmake option."

```bash
cmake -B build -DGGML_METAL=OFF
cmake --build build --config Release
```

"When built with Metal support, you can explicitly disable GPU inference with the
`--n-gpu-layers 0` command-line argument."

One more configure-time option appears in the top-level `CMakeLists.txt` strictly as the
target of a legacy deprecation alias: the line
`llama_option_depr(WARNING LLAMA_METAL_EMBED_LIBRARY GGML_METAL_EMBED_LIBRARY)` maps the
old name onto `GGML_METAL_EMBED_LIBRARY`, and the build page does not describe it.

## Vulkan Backend

"The Vulkan backend needs the Vulkan C and C++ headers and the loader development
library. It builds Shaderc from source using CMake 3.22.1 or newer and Python 3." If you
keep a local Shaderc checkout (v2026.4 or newer, after running `python3
utils/git-sync-deps`), point CMake at it with
`-DGGML_VULKAN_SHADERC_SOURCE_DIR=/path/to/shaderc`. If you link a static build of the
backend into an application that also links its own static copy of glslang or
SPIRV-Tools, pass `-DGGML_VULKAN_SHADERC_SHARED=ON`.

On Debian or Ubuntu, install the Vulkan development package and Python:

```bash
sudo apt-get install libvulkan-dev python3
```

You can also use the LunarG Vulkan SDK; source its `setup-env.sh` in the shell where you
build. Then configure and build:

```bash
cmake -B build -DGGML_VULKAN=ON -DCMAKE_BUILD_TYPE=Release
cmake --build build
```

After the build finishes, test the binary:

```bash
./build/bin/llama-cli -m "PATH_TO_MODEL" -p "Hi you how are you" -ngl 99
```

The docs say you should see ggml_vulkan detect your GPU, for example:

```text
ggml_vulkan: Using Intel(R) Graphics (ADL GT2) | uma: 1 | fp16: 1 | warp size: 32
```

## AMD ROCm/HIP Backend

"This provides GPU acceleration on HIP-supported AMD GPUs." "Make sure to have ROCm
installed." On Linux, assuming a gfx1030-compatible AMD GPU:

```bash
HIPCXX="$(hipconfig -l)/clang" HIP_PATH="$(hipconfig -R)"     cmake -S . -B build -DGGML_HIP=ON -DGPU_TARGETS=gfx1030 -DCMAKE_BUILD_TYPE=Release     && cmake --build build --config Release -- -j 16
```

"Note: `GPU_TARGETS` is optional, omitting it will build the code for all GPUs in the
current system." If you hit the ROCm device library error below, search for a directory
under `HIP_PATH` containing `oclc_abi_version_400.bc` and pass it via
`HIP_DEVICE_LIB_PATH`:

```text
clang: error: cannot find ROCm device library; provide its path via '--rocm-path' or '--rocm-device-lib-path', or pass '-nogpulib' to build without ROCm device library
```

```bash
HIPCXX="$(hipconfig -l)/clang" HIP_PATH="$(hipconfig -p)" HIP_DEVICE_LIB_PATH=<directory-you-just-found>     cmake -S . -B build -DGGML_HIP=ON -DGPU_TARGETS=gfx1030 -DCMAKE_BUILD_TYPE=Release     && cmake --build build -- -j 16
```

On Windows, use the x64 Native Tools Command Prompt for VS, assuming a
gfx1100-compatible AMD GPU (the docs map gfx1100 to Radeon RX 7900XTX/XT/GRE):

```bat
set PATH=%HIP_PATH%\bin;%PATH%
cmake -S . -B build -G Ninja -DGPU_TARGETS=gfx1100 -DGGML_HIP=ON -DCMAKE_C_COMPILER=clang -DCMAKE_CXX_COMPILER=clang++ -DCMAKE_BUILD_TYPE=Release
cmake --build build
```

## Common Build Failure Modes & Fixes

| Symptom | Cause | Fix (per build.md) |
|---------|-------|--------------------|
| `nvcc warning : Cannot find valid GPU for '-arch=native', default arch is used` | `nvcc` cannot detect your GPU | Do a non-native build, or explicitly specify CUDA architectures with `-DCMAKE_CUDA_ARCHITECTURES` |
| Crash when GPU VRAM is exhausted | VRAM exhausted | Set `GGML_CUDA_ENABLE_UNIFIED_MEMORY=1` on Linux; on Windows use `System Memory Fallback` in the NVIDIA control panel |
| Static symbol clash when linking glslang or SPIRV-Tools | The application links its own static copy | Pass `-DGGML_VULKAN_SHADERC_SHARED=ON` to build Shaderc into a separate `ggml-vulkan-shaderc` shared library |
| `clang: error: cannot find ROCm device library` | ROCm device library not found | Search for a directory under `HIP_PATH` containing `oclc_abi_version_400.bc` and pass it via `HIP_DEVICE_LIB_PATH=<directory-you-just-found>` |
| `--config Release` appears to be ignored | Single-config generators (e.g. default Unix Makefiles) just ignore the `--config` flag | Set the build type at configure time with `-DCMAKE_BUILD_TYPE=Debug` (or `Release`) instead |

## Sources

- [Build llama.cpp locally](https://raw.githubusercontent.com/ggml-org/llama.cpp/master/docs/build.md) (accessed 2026-12-17)
- [GGML Operations](https://raw.githubusercontent.com/ggml-org/llama.cpp/master/docs/ops.md) (accessed 2026-12-17)
- [llama.cpp CMakeLists.txt](https://raw.githubusercontent.com/ggml-org/llama.cpp/master/CMakeLists.txt) (accessed 2026-12-17)

*Published by AllieCat Productions (online digital publishing & tools).*
