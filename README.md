# pbr-rattle

**Zero-dependency, formally verified, bit-for-bit deterministic Procedural PBR Texture & Material Synthesizer + MCP Server** in one **232 KB** statically linked x86-64 Linux binary written in [Rattle](https://github.com/rattle-foundation/rattle) + AnTT.

No Blender. No Substance Designer. No GPU driver. No Python, NumPy, Pillow, or ImageMagick. Generate seamless tileable 5-map PBR material packs (**Albedo + OpenGL Tangent-Space Normal + Roughness + Height + Cavity AO**) plus a **3×2 Blinn-Phong lit 2×2 tiled contact sheet** in ~22–76 ms at 512×512 — bit-for-bit identical across runs and machines.

[![Built with maraca](https://img.shields.io/badge/built%20with-maraca-f5b82e)](https://github.com/apenugon/maraca)
[![maraca.dev pbr_rattle_core proof](https://maraca.dev/badge/pbr_rattle_core.svg)](https://maraca.dev/#/seeds/pbr_rattle_core)
[![maraca.dev pbr_rattle_core couplet](https://maraca.dev/badge/pbr_rattle_core-couplet.svg)](https://maraca.dev/#/seeds/pbr_rattle_core)
[![maraca.dev pbr_rattle proof](https://maraca.dev/badge/pbr_rattle.svg)](https://maraca.dev/#/seeds/pbr_rattle)

---

## Live Rendered Output (100% Pure Rattle PNGs)

Every image below was synthesized directly by `./pbr_rattle --all --size 256` with zero external libraries:

| Brick | Cobblestone |
| :---: | :---: |
| ![Brick 5-map PBR sheet](docs/img/brick_sheet.png) | ![Cobblestone 5-map PBR sheet](docs/img/cobblestone_sheet.png) |

| Brushed Metal | Wood Planks |
| :---: | :---: |
| ![Brushed Metal 5-map PBR sheet](docs/img/brushed_metal_sheet.png) | ![Wood Planks 5-map PBR sheet](docs/img/wood_planks_sheet.png) |

| Sci-Fi Panel | Terrain Rock |
| :---: | :---: |
| ![Sci-Fi Panel 5-map PBR sheet](docs/img/sci_fi_panel_sheet.png) | ![Terrain Rock 5-map PBR sheet](docs/img/terrain_rock_sheet.png) |

---

## Install & Quickstart

### Option 1: Prebuilt Static Linux Binary (232 KB, zero dependencies)

```bash
curl -fsSL https://github.com/apenugon/pbr-rattle/releases/download/v0.2.0/pbr-rattle-x86_64-linux -o pbr-rattle
chmod +x pbr-rattle
mkdir -p out && ./pbr-rattle --all -o out --size 512
```

### Option 2: Install from Source via `maraca`

```bash
maraca install pbr_rattle
# or add the verified core crate with upstream cargo-rattle (built-in maraca index):
cargo rattle add pbr_rattle_core --index maraca
mkdir -p out && pbr_rattle cobblestone -o out --size 1024
```

### CLI Usage

```text
pbr-rattle [PRESET] [-o OUTDIR] [--size N] [--all] [--check] [--bench N]
pbr-rattle --mcp

PRESETS:
  brick | cobblestone | brushed_metal | wood_planks | sci_fi_panel | terrain_rock

OPTIONS:
  -o, --out DIR   Output directory for PNG packs (default: .)
  --size N        Power-of-two texture size: 64 128 256 512 1024 2048 4096 (default: 256)
  --all           Generate all 6 presets
  --mcp           Run as a stdio Model Context Protocol (MCP) JSON-RPC 2.0 server
  --check         Verify guards + generation without writing files
```

### Native MCP Server (`--mcp`)

Use `pbr-rattle --mcp` as a zero-Blender, bit-for-bit deterministic procedural PBR texture MCP server (JSON-RPC 2.0 stdio, `2024-11-05` / `2025-03-26`) for Claude Desktop, Cursor, Windsurf, and 3D/game-dev coding agents:

```json
{
  "mcpServers": {
    "pbr-rattle": {
      "command": "/usr/local/bin/pbr-rattle",
      "args": ["--mcp"]
    }
  }
}
```

Exposed tools:
- **`list_pbr_presets`** — lists all 6 procedural PBR material presets and supported resolutions (`64..4096`).
- **`generate_pbr_pack`** — generates all 6 seamless tileable PNG maps (`albedo`, `normal`, `roughness`, `height`, `ao`, + lit `sheet`) into `output_dir` in ~22–76 ms.
  --bench N       Run the generation pipeline N times and report timing
```

Per preset, `pbr-rattle` writes 6 PNG files:
- `<preset>_albedo.png` (24-bit RGB)
- `<preset>_normal.png` (24-bit RGB OpenGL tangent-space normal map, flat = `(127, 127, 255)`)
- `<preset>_roughness.png` (8-bit grayscale RGB)
- `<preset>_height.png` (8-bit grayscale RGB)
- `<preset>_ao.png` (8-bit cavity + valley ambient occlusion)
- `<preset>_sheet.png` (3×2 contact sheet with all 5 maps + Blinn-Phong lit 2×2 seamless tiled preview)

---

## Benchmarks

Measured on AMD Ryzen Threadripper PRO 9955WX (single-threaded, `o3 = true`, static x86-64 ELF):

| Preset | Resolution | Full 5-Map Pack Time | Notes |
| --- | :---: | :---: | --- |
| `wood_planks` | 512×512 | **22.4 ms** | Staggered oak planks + cathedral rings + Sobel normal + AO + roughness |
| `brushed_metal` | 512×512 | **26.6 ms** | Anisotropic brushed steel + Sobel normal + AO + roughness |
| `brick` | 512×512 | **27.8 ms** | Running-bond brick + FBM grain + Sobel normal + AO + roughness |
| `sci_fi_panel` | 512×512 | **30.8 ms** | Beveled hull panels + cyan trim + Sobel normal + AO + roughness |
| `cobblestone` | 512×512 | **56.8 ms** | Torus Worley cellular granite + FBM + Sobel normal + AO + roughness |
| `terrain_rock` | 512×512 | **75.8 ms** | 5-oct ridged + 4-oct FBM + Worley fractures + Sobel normal + AO + roughness |
| `brick` | 1024×1024 | **100.3 ms** | 1M pixels × 5 PBR maps |
| `cobblestone` | 1024×1024 | **235.3 ms** | 1M pixels × 5 PBR maps |

Compared against a stripped-down pure-Python 3-map brick baseline (`bench/compare_pbr.py`, without FBM noise, AO, or roughness):

| Workload | `pbr-rattle` (full 5-map + FBM) | Pure Python (3-map, no noise) | Speedup |
| --- | :---: | :---: | :---: |
| 512×512 | **27.8 ms** | 232.9 ms | **8.4× faster** |
| 1024×1024 | **100.3 ms** | 1,000.4 ms | **10.0× faster** |

Core guard microbenchmarks (`maraca bench` on `pbr_rattle_core`) are published live on [maraca.dev/#/seeds/pbr_rattle_core](https://maraca.dev/#/seeds/pbr_rattle_core).

---

## Formal Verification Scope (Honest Accounting)

We split verification cleanly between the mathematically spec-verified core library and the whole-program verified CLI binary (see [PROOFS.md](PROOFS.md) for full theorem-by-theorem details):

- **`crates/pbr_rattle_core` (`★ FULL SPEC`, 12/12 `#[total]` public functions, 0 axioms, 0 holes):**
  - 100% value-level AnTT specification equivalence (`specs/Lib.antt` + `proofs/Lib.antt`)
  - **Couplet uniqueness:** `12/12 ONE-LINER` (0 loose, 0 impossible) via `notrabbits/rattle-couplet`
  - **Proof mutation testing:** `12/12` mutants killed (`100.0%`) via `maraca shake --mutate`
  - Proves seamless torus wrap & step invariants (`torus_wrap`, `torus_step_plus_one`, `torus_step_minus_one`), power-of-two texture dimension guards (`tex_dim_valid_guard`), overflow-free RGB/pixel indexing (`pixel_index_bounds_guard`, `png_rgb_buffer_size_guard`), `[0..=255]` closure of `clamp_u8`, bidirectional `fixed_lerp_u8`, `smoothstep_u8`, `normal_component_encode`, `ao_occlusion_channel`, and `fbm_octaves_guard`.
- **Root `pbr_rattle` binary (`proved = true`, 0 axioms, 0 holes, 5/5 tests):**
  - Formally proved memory-safe, bounds-safe, and integer-overflow-free across all noise, material synthesis, Sobel normal/AO derivation, Blinn-Phong preview, and pure-Rattle PNG encoding code.
  - Aesthetic visual quality and OS filesystem writes (`#[unconfined]` in `main.rt`) are outside the AnTT kernel and verified by tests + visual inspection of rendered PNGs.

---

## License

Apache-2.0 — see [LICENSE](LICENSE).
