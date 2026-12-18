#!/usr/bin/env python3
"""Audit a Cup Stacking LeRobot dataset against the graded success criterion.

`scripts/store.py verify` checks where the cups *started* (the Object Poses
spec).  This tool checks where they *ended*: the last recorded frame of each
episode carries the per-frame `object_position.<name>` values, so the stack can
be judged with the same rule the graded rollout uses (eval/cup_stacking_eval.py):

    |blue_x - pink_x| <= 0.02
    |blue_y - pink_y| <= 0.02
    0.08 <= blue_z - pink_z <= 0.10

Experiment 1's state-machine recorder used +-5 cm in x/y and no z check, so
some of its "successful" demonstrations may not be graded-valid stacks.  Run
this on an existing dataset to measure that, and on Experiment 2 datasets to
confirm the aligned state-machine check produces graded-valid demonstrations.

CPU only: reads the parquet shards, never decodes video.

Usage:
    uv run python team_docs/tools/audit_cup_stack_demos.py \
        --dataset datasets/poeyjeong/cup-stacking-entry

Exit codes: 0 all episodes are graded-valid (or no --strict and the report was
written), 1 a demonstration failed the graded criterion under --strict,
2 the dataset cannot be read.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

OBJECT_POSITION_KEY_PREFIX = "object_position."
BLUE = "blue_cup"
PINK = "pink_cup"

XY_TOLERANCE = 0.02
Z_RANGE = (0.08, 0.10)


class AuditError(ValueError):
    """The dataset cannot be read for a final-stack audit."""


def _position_keys(features: dict) -> tuple[str, str]:
    blue_key = f"{OBJECT_POSITION_KEY_PREFIX}{BLUE}"
    pink_key = f"{OBJECT_POSITION_KEY_PREFIX}{PINK}"
    for key in (blue_key, pink_key):
        if key not in features:
            raise AuditError(
                f"meta/info.json declares no '{key}' feature; record with "
                "simulator.utils.lerobot_recorder.LeRobotRecorderManager"
            )
        shape = list(features[key].get("shape", []))
        if shape != [3]:
            raise AuditError(f"Feature '{key}' has shape {shape}; expected [3]")
    return blue_key, pink_key


def read_final_positions(dataset_root: str | Path) -> dict[int, tuple[tuple[float, float, float], tuple[float, float, float]]]:
    """episode -> (blue_xyz, pink_xyz) at the episode's highest frame_index."""
    root = Path(dataset_root)
    info_path = root / "meta" / "info.json"
    if not info_path.is_file():
        raise AuditError(f"Not a LeRobot dataset: {info_path} does not exist")
    features = json.loads(info_path.read_text()).get("features", {})
    blue_key, pink_key = _position_keys(features)

    shards = sorted((root / "data").glob("**/*.parquet"))
    if not shards:
        raise AuditError(f"No parquet shards under {root / 'data'}")

    columns = ["episode_index", "frame_index", blue_key, pink_key]
    tables = []
    for shard in shards:
        missing = sorted(set(columns) - set(pq.read_schema(shard).names))
        if missing:
            raise AuditError(f"{shard.relative_to(root)} is missing columns: {', '.join(missing)}")
        tables.append(pq.read_table(shard, columns=columns))
    table = pa.concat_tables(tables)

    if table.num_rows == 0:
        raise AuditError(f"Parquet shards under {root / 'data'} contain 0 rows")

    episodes = table.column("episode_index").to_numpy()
    frames = table.column("frame_index").to_numpy()
    order = np.lexsort((frames, episodes))
    sorted_episodes = episodes[order]
    # Within the (episode, frame) sort the last row of each episode is its highest
    # frame_index, whatever order the shards were concatenated in.
    last_positions = np.flatnonzero(np.r_[sorted_episodes[1:] != sorted_episodes[:-1], True])
    rows = table.take(pa.array(order[last_positions])).to_pydict()

    result: dict[int, tuple[tuple[float, float, float], tuple[float, float, float]]] = {}
    for row, episode_index in enumerate(rows["episode_index"]):
        blue = rows[blue_key][row]
        pink = rows[pink_key][row]
        if blue is None or pink is None:
            raise AuditError(f"episode {episode_index} has a null object_position value")
        result[int(episode_index)] = (
            (float(blue[0]), float(blue[1]), float(blue[2])),
            (float(pink[0]), float(pink[1]), float(pink[2])),
        )
    return result


def graded_valid(blue: tuple[float, float, float], pink: tuple[float, float, float]) -> bool:
    dx = blue[0] - pink[0]
    dy = blue[1] - pink[1]
    dz = blue[2] - pink[2]
    return (
        abs(dx) <= XY_TOLERANCE
        and abs(dy) <= XY_TOLERANCE
        and Z_RANGE[0] <= dz <= Z_RANGE[1]
    )


def build_report(positions: dict[int, tuple[tuple[float, float, float], tuple[float, float, float]]]) -> dict:
    rows = []
    for episode in sorted(positions):
        blue, pink = positions[episode]
        dx, dy, dz = (blue[i] - pink[i] for i in range(3))
        rows.append(
            {
                "episode": episode,
                "dx": dx,
                "dy": dy,
                "dz": dz,
                "valid": graded_valid(blue, pink),
            }
        )
    offsets = np.array([[r["dx"], r["dy"], r["dz"]] for r in rows], dtype=float)
    valid = sum(1 for r in rows if r["valid"])
    stats = {}
    if len(rows):
        stats = {
            "dx_min": float(np.min(offsets[:, 0])),
            "dx_max": float(np.max(offsets[:, 0])),
            "dy_min": float(np.min(offsets[:, 1])),
            "dy_max": float(np.max(offsets[:, 1])),
            "dz_min": float(np.min(offsets[:, 2])),
            "dz_max": float(np.max(offsets[:, 2])),
        }
    return {"episodes": rows, "valid": valid, "total": len(rows), "stats": stats}


def print_text(report: dict) -> None:
    print("Cup Stacking final-stack audit (graded criterion: |dx|,|dy| <= 0.02, 0.08 <= dz <= 0.10)")
    print("episode     dx       dy       dz   graded-valid")
    for row in report["episodes"]:
        print(
            f"{row['episode']:>7} "
            f"{row['dx']:>+8.4f} {row['dy']:>+8.4f} {row['dz']:>+8.4f}   "
            f"{'yes' if row['valid'] else 'NO'}"
        )
    print()
    print(f"Graded-valid demonstrations: {report['valid']}/{report['total']}")
    if report["stats"]:
        s = report["stats"]
        print(
            "Offset ranges: "
            f"dx [{s['dx_min']:+.4f}, {s['dx_max']:+.4f}]  "
            f"dy [{s['dy_min']:+.4f}, {s['dy_max']:+.4f}]  "
            f"dz [{s['dz_min']:+.4f}, {s['dz_max']:+.4f}]"
        )
    if report["valid"] < report["total"]:
        print(
            "WARNING: "
            f"{report['total'] - report['valid']} demonstration(s) do not satisfy the graded "
            "success criterion; they were saved by a looser collector check."
        )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dataset", required=True, help="Local LeRobot dataset root (contains meta/info.json)")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Exit 1 when at least one episode is not a graded-valid stack",
    )
    args = parser.parse_args(argv)

    try:
        positions = read_final_positions(args.dataset)
        report = build_report(positions)
    except AuditError as exc:
        print(f"audit error: {exc}", file=sys.stderr)
        return 2

    if args.format == "json":
        print(json.dumps(report, indent=2))
    else:
        print_text(report)

    if args.strict and report["valid"] != report["total"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
