# MI210 experiment data

Start with [the 70 solver timings](mi210-timings.csv). At each of seven grid sizes,
OpenMP target and HIP each ran five times for 5,000 Jacobi iterations. Dividing
mean OpenMP time by mean HIP time gives **2.01×** at 1,152 × 1,152 and **1.03×**
at 18,432 × 18,432.

Both timers included transfers. Only the OpenMP timer included device
allocation. The effect may be larger on short runs. See the
[timing boundaries](../docs/evidence.md#main-gpu-comparison).

| Question | Record | What it covers |
| --- | --- | --- |
| Which settings produced the results? | [Experiment settings](experiment.json) | GPU, compilers, block dimensions, STREAM reference and log fingerprints |
| Where did time go on the GPU? | [Profiler samples](mi210-profiler.csv) | Kernel durations and memory traffic collected in separate passes at two sizes |
| How did time change with iteration count? | [Iteration sweep](mi210-iteration-sweep.csv) | 500 to 10,000 iterations on a fixed 1,152 × 1,152 grid |
| How much did block shape matter? | [Block sweep](mi210-block-shapes.csv) | Nine shapes with 256 threads each and three repeats per shape |
| Did the GPU results agree? | [Scalar checks](scalar-validation.csv) | Serial, OpenMP and HIP checksums and update errors in four configurations |
| Which checks compared every grid value? | [Local host checks](local-host-validation.json) | Four small serial and OpenMP cases with GPU offload disabled |

[Recreate the charts](../README.md#recreate-the-charts) · [Read the measurement notes](../docs/evidence.md)
