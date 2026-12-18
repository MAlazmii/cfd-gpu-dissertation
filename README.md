# Evaluation of OpenMP and HIP for GPU Acceleration of a 2D CFD Stencil

For my 2025–26 MSc dissertation in High Performance Computing at the
University of Edinburgh, I ported a supplied 2D CFD stencil to HIP. I compared
it with the OpenMP target implementation on an AMD Instinct MI210. The ratio
of mean OpenMP to HIP runtime narrowed from **2.01×** at 1,152 × 1,152 to
**1.03×** at 18,432 × 18,432. The solvers ran the same Jacobi update and
copy-back steps. Both timers included data transfers, but only the OpenMP timer
included device allocation. This [timing difference](docs/evidence.md#main-gpu-comparison)
can have a larger effect on short runs.

[Browse the data](data/README.md) · [View all 70 timings](data/mi210-timings.csv) · [Recreate the charts](#recreate-the-charts)

[Citable evidence snapshot](https://github.com/MAlazmii/cfd-gpu-dissertation/releases/tag/evidence-v1.0.0) · [Citation](CITATION.cff)

<picture>
  <source media="(max-width: 767px)" srcset="figures/mi210-speedup-mobile.png">
  <img src="figures/mi210-speedup.png" alt="The ratio of mean OpenMP time to mean HIP time falls from 2.01 at the smallest grid to 1.03 at the largest of seven sizes on an AMD MI210.">
</picture>

Both layouts use the actual grid side lengths. Each ratio uses five recorded
runs per implementation and size. At 1.0, the two implementations took the
same time.

## What the recorded experiments show

| Interior grid | OpenMP target, mean µs/iteration | Native HIP, mean µs/iteration | OpenMP / HIP |
| --- | ---: | ---: | ---: |
| 1,152 × 1,152 | 184.0 | 91.4 | 2.01× |
| 9,216 × 9,216 | 2,364.3 | 2,241.8 | 1.05× |
| 18,432 × 18,432 | 9,085.2 | 8,816.8 | 1.03× |

The main comparison covers seven sizes and five sequential 5,000-iteration
runs per implementation and size. For the Roofline analysis, I used the
[measured STREAM Triad rate](data/experiment.json) of 1,312.1 GB/s as the
memory bandwidth ceiling. On the largest grid, estimated effective bandwidth
reached 94.0% of that reference for HIP and 91.2% for OpenMP, assuming 32 bytes
per interior point per iteration.

I used rocprof to collect [kernel timings and memory traffic](data/mi210-profiler.csv)
in separate passes at two smaller grid sizes. The high-bandwidth memory
counters recorded about 31.95 bytes per point per iteration for both solvers
at 9,216 × 9,216. The [profiling notes](docs/evidence.md#bandwidth-and-profiler-records)
explain which kernel calls those counters cover.

<details>
<summary>Show absolute iteration times and effective bandwidth</summary>

![Two MI210 plots show the measured iteration times and the estimated bandwidth relative to a measured Triad reference.](figures/mi210-comparison.png)

</details>

![Two diagnostic plots showing solver time versus iteration count at a 1,152 square grid and the runtime of nine HIP block shapes at a 9,216 square grid.](figures/mi210-diagnostics.png)

Two separate diagnostics help explain the performance gap. At 1,152 × 1,152,
the iteration sweep fitted 130.7 µs per iteration for OpenMP and 40.9 µs for
HIP. The profiled stencil and copy-back kernels took about 44.9 µs and 40.7 µs
per iteration, respectively, in separate profiling passes. This points to a
difference outside the profiled main kernels. The measurements do not isolate
a specific runtime operation.

In a separate [tuning experiment](data/mi210-block-shapes.csv), I tested
nine HIP block shapes with 256 threads each. At 9,216 × 9,216, the 1 × 256
block took **15.6×** as long per iteration as the fastest shape, 128 × 2.

## Numerical checks

The archived HIP, OpenMP target and serial checks agree at the printed
precision for the interior checksum and normalized update error in four
configurations. A fresh local host check also compared complete serial and
OpenMP host-fallback fields against a separate reference on four small cases.
The local check used offload disabled. The archived GPU checks establish
agreement of the recorded scalar diagnostics.

## Recreate the charts

From this branch, use Python 3.11 or later with the pinned plotting dependency.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/render_readme_figures.py regenerated-readme-figures
python scripts/plot_results.py
```

The first script validates all 70 [timings](data/mi210-timings.csv) and writes
both README speedup PNGs to a new directory. The second regenerates the detailed
comparison and diagnostics under `figures/` using the timings,
[iteration sweep](data/mi210-iteration-sweep.csv) and
[block-shape sweep](data/mi210-block-shapes.csv). These commands plot the recorded
data on a CPU. The original experiment ran on ARCHER2. The solver source
remains in the dissertation archive. The [methods and evidence notes](docs/evidence.md) document the timing boundaries,
compiler settings, validation and source attribution. The
[source review](docs/source-review.md) explains the solver and the scope of the
fresh local check.
