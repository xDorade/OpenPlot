# Architecture

The browser loads the SVG locally. The planner in `openplot/studio.html` samples paths at intervals of at most 0.25 mm, estimates nesting by point containment and visits deeper contours first. Within a depth it chooses a nearby sampled start point. This heuristic can round corners and assumes simple, non-touching contours. Time estimates omit travel, acceleration and tool lifts.

The JSON plan contains millimetre coordinates and feed in mm/min. Repeated passes are already expanded in paths. The standalone simulator validates the plan and recomputes distance from its points.

The loopback server in `studio.py` serves the UI and dispatches local actions. `link.py` owns the BLE session. `check.py` reads five standard information fields. `handoff.py` prepares a fixed sample for manual import on macOS. No BLE writes are implemented.

## Tests

Run from the root with Python 3.10+ and Node.js 18+ for the planner tests.

    python3 -m unittest discover -s tests -v
    node tests/planner.cjs

The tests use synthetic devices and mocked macOS actions. They do not operate physical hardware. For a manual acceptance test use the README sample, then try Example.svg. Expect three contours and approximately 284 mm of cutting travel at original size.
