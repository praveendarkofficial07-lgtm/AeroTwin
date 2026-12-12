# Network size comparison (Day 3)

## Setup
- Problem: 3D heat equation on the unit cube, inputs (x, y, z, t)
- Training: 5000 epochs, Adam (lr 1e-3, halved every 1500 epochs), seed 42
- Samples per step: 4000 interior, 500 initial, 1000 boundary points
- Evaluation: 20,000 fresh random points against the exact solution
- Hardware: Apple GPU (MPS)
- Script: `compare_sizes.py`; raw numbers in `network_size_results.csv`

## Results

| Size | Parameters | PDE loss | Mean abs error | Relative L2 | Time |
|---|---|---|---|---|---|
| Small (32 x 3) | 2,305 | 9.57e-03 | 8.37e-03 | 7.45% | 33 s |
| Medium (64 x 4) | 12,865 | 2.26e-03 | 4.41e-03 | 4.04% | 69 s |
| Large (128 x 4) | 50,305 | 8.60e-04 | 2.29e-03 | 2.17% | 132 s |

## Findings
(Write in your own words: how error changed with size, how training time
changed, and what the PDE loss did.)

## Limitations
- Each size was trained once, so differences could partly be random variation.
- All networks got the same 5000 epochs; the smaller ones may be under-trained
  rather than lacking capacity.

## Decision
(Which size you will use for fast experiments, and which for final results,
and why.)