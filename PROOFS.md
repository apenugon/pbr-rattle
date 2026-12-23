# Formal Verification & Trust Boundary (`pbr-rattle`)

`pbr-rattle` separates its mathematically specified core invariants (`crates/pbr_rattle_core`) from its whole-program verified binary synthesizer (`src/`).

## 1. Core Library: `pbr_rattle_core` (`★ FULL SPEC`)

Verified with `maraca shake --mutate` (0 axioms, 0 proof holes, 7/7 tests passing):

| Verification Gate | Result |
| --- | --- |
| Proof tier | **`★ FULL SPEC` (`12/12` public functions)** |
| Admitted axioms / `?` holes | **`0` axioms, `0` holes** |
| Couplet uniqueness (`rattle-couplet`) | **`12/12 ONE-LINER`** (`0` loose, `0` impossible) |
| Proof mutation testing (`--mutate`) | **`12/12` mutants killed (`100.0%`)** |
| Purity & termination | All 12 functions proved `#[total]` and pure (zero IO) |

### Proved Functions & Specifications (`crates/pbr_rattle_core/specs/Lib.antt`)

1. **`torus_wrap(coord, period)`** — exact modular torus reduction `coord % period` with proved `< period` range.
2. **`torus_step_plus_one(coord, period)`** — exact seamless `+1` neighbor wrap `(coord + 1) % period`.
3. **`torus_step_minus_one(coord, period)`** — exact seamless `-1` neighbor wrap (`0 -> period - 1`, `c -> c - 1`) for seamless Sobel and Worley stencils.
4. **`tex_dim_valid_guard(size)`** — exact power-of-two whitelist `{64, 128, 256, 512, 1024, 2048, 4096}`.
5. **`pixel_index_bounds_guard(x, y, w, h)`** — exact 2D raster containment `x < w && y < h`.
6. **`clamp_u8(v)`** — exact saturation to `[0, 255]`.
7. **`fixed_lerp_u8(a, b, t)`** — exact bidirectional fixed-point linear interpolation `(a * (255 - t) + b * t) / 255` with proved `[0, 255]` closure and exact endpoints (`t = 0 => a`, `t = 255 => b`).
8. **`smoothstep_u8(t)`** — exact fixed-point cubic Hermite curve on `[0, 255]` with proved `[0, 255]` closure.
9. **`normal_component_encode(biased)`** — exact tangent-space `[0, 510] -> [0, 255]` encoding (`biased / 2`).
10. **`ao_occlusion_channel(base, occ)`** — exact multiplicative AO darkening `(base * occ) / 255`, proved monotone (`<= base`) and `[0, 255]`-closed.
11. **`fbm_octaves_guard(octaves)`** — exact octave bound `1 <= octaves <= 8`.
12. **`png_rgb_buffer_size_guard(w, h, channels)`** — exact overflow-safe PNG dimension & channel validation (`1 <= w, h <= 4096`, `channels in {1, 3, 4}`).

## 2. Root Binary: `pbr_rattle` (`proved = true`, 0 axioms, 0 holes)

- **Proved by Rattle + AnTT:** Every module (`src/noise.rt`, `src/materials.rt`, `src/lit_preview.rt`, `src/png.rt`, `src/main.rt`) compiles with `require_proved = true`, `0 axioms`, and `0 proof holes`. All buffer accesses, pixel offsets, integer arithmetic, Sobel stencils, Worley neighborhood lookups, CRC-32/Adler-32 loops, and zlib STORE segmentation are statically proved memory-safe, bounds-safe, and free of undefined behavior.
- **Outside the AnTT proof kernel (disclosed transparently):**
  - OS filesystem calls and stdout/stderr writes in `src/main.rt` (`#[unconfined]`).
  - Perceptual / artistic aesthetics of the six procedural materials (verified by rendering and inspecting all 6 PNG contact sheets in `docs/img/`).
  - Full RFC 2083 PNG / RFC 1950 zlib byte-stream equivalence beyond known-answer unit tests (`test_png_signature_and_chunks`, `test_adler_and_crc32` checking RFC 1950 Adler-32 `"Wikipedia" == 0x11E60398` and IEEE CRC-32 `"123456789" == 0xCBF43926`).
