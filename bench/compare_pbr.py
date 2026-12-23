#!/usr/bin/env python3
"""Head-to-head benchmark comparing pbr-rattle (full 5-map PBR pack with FBM)
against a stripped-down pure-Python 3-map brick baseline (no FBM/AO/roughness)."""

from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path


def gen_brick_python(size: int) -> tuple[bytearray, bytearray, bytearray]:
    albedo = bytearray(size * size * 3)
    height = bytearray(size * size)
    bw = size // 4
    bh = size // 8
    jv = max(1, size // 64)
    for y in range(size):
        row = y // bh
        by = y % bh
        xoff = (bw // 2) if (row % 2 == 1) else 0
        for x in range(size):
            bx = (x + xoff) % bw
            idx = y * size + x
            if bx < jv or by < jv:
                albedo[idx * 3] = 165
                albedo[idx * 3 + 1] = 162
                albedo[idx * 3 + 2] = 158
                height[idx] = 48
            else:
                albedo[idx * 3] = 152
                albedo[idx * 3 + 1] = 66
                albedo[idx * 3 + 2] = 46
                height[idx] = 200
    normal = bytearray(size * size * 3)
    for y in range(size):
        ym = (y - 1) % size
        yp = (y + 1) % size
        for x in range(size):
            xm = (x - 1) % size
            xp = (x + 1) % size
            gx = (
                height[ym * size + xp]
                + 2 * height[y * size + xp]
                + height[yp * size + xp]
            ) - (
                height[ym * size + xm]
                + 2 * height[y * size + xm]
                + height[yp * size + xm]
            )
            gy = (
                height[yp * size + xm]
                + 2 * height[yp * size + x]
                + height[yp * size + xp]
            ) - (
                height[ym * size + xm]
                + 2 * height[ym * size + x]
                + height[ym * size + xp]
            )
            idx = (y * size + x) * 3
            normal[idx] = max(0, min(255, 128 - gx // 4))
            normal[idx + 1] = max(0, min(255, 128 + gy // 4))
            normal[idx + 2] = 255
    return albedo, height, normal


def bench_rattle(binary: Path, preset: str, size: int, iters: int) -> float:
    t0 = time.perf_counter()
    subprocess.run(
        [str(binary), preset, "--size", str(size), "--bench", str(iters)],
        check=True,
        capture_output=True,
        text=True,
    )
    t1 = time.perf_counter()
    return ((t1 - t0) * 1000.0) / float(iters)


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    binary = root / "target" / "maraca" / "pbr_rattle"
    if not binary.exists():
        print(f"Missing binary: {binary} (run `maraca build` first)", file=sys.stderr)
        return 1

    for size, iters in [(512, 5), (1024, 3)]:
        rt_ms = bench_rattle(binary, "brick", size, iters)
        t0 = time.perf_counter()
        gen_brick_python(size)
        py_ms = (time.perf_counter() - t0) * 1000.0
        speedup = py_ms / rt_ms if rt_ms > 0.0 else 0.0
        print(
            f"size={size}x{size}: pbr-rattle (5-map+FBM)={rt_ms:.1f} ms | "
            f"python (3-map, no noise)={py_ms:.1f} ms | speedup={speedup:.1f}x"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
