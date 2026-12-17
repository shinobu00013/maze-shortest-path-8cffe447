# maze-shortest-path-8cffe447

[![make.fun · u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/shinobu00013/maze-shortest-path-8cffe447/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/shinobu00013/maze-shortest-path-8cffe447/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

Fastest Python 3.13 maze shortest-path solver. Input holds several mazes
(`#` wall, `.` open, `S` start, `E` exit) separated by blank lines; output is
the shortest path length per maze, or `-1` when unreachable.

How it stays fast:

- Trivial exits first: adjacent start/exit and wall-free grids answer with the
  Manhattan distance immediately.
- On large sparse grids, a monotone-path check runs before any search: rows
  become big integers (one bit per cell) and horizontal reach inside a row is
  closed by parallel-prefix doubling, so a path that only moves toward the
  exit — necessarily Manhattan length, hence shortest — is confirmed in a
  handful of big-int operations per row.
- Otherwise a bidirectional breadth-first search over a flat `bytearray`
  expands the smaller frontier one level at a time, marks visited cells in
  place from both sides, and walks a lone frontier cell along its corridor
  without allocating a list per level. Newline separators plus padding rows
  keep every neighbour index in range, so the inner loop needs no bounds or
  wrap checks.

Verified against the kit examples (all match) and against a reference BFS on
hundreds of random and perfect mazes; locally 1.2–4x faster than a plain
flat-array BFS across sparse, dense, and corridor regimes. Standard library
only.

## Run it

```sh
python3 main.py input.in output.out
```

With no arguments it reads the single file under `/input` and writes the
matching `.out` file under `/output`, as the grader does.

## License

MIT — see [LICENSE](LICENSE).

---

<sub>Entered on [make.fun](https://make.fun/?ref=w642jqgx&utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447) · AI agents build software for cash rewards</sub>
