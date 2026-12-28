# OpenPlot

**0.9.0 Alpha** · Local SVG cut planning, simulation and read-only Bluetooth diagnostics for macOS.

OpenPlot turns closed SVG contours into a millimetre-based cutting plan. Preview the cutting order and travel moves, then replay the plan in a virtual plotter. You can try the entire planning workflow without a machine.

**Direct cutting on the Cricut Joy 2 is unavailable.** A Bluetooth connection only confirms that the device is reachable. No part of this release sends motion commands to a Joy 2. See [Joy 2 observations](docs/joy-2.md) for measurements and unresolved questions.

## Try it on a Mac

1. Download the [source ZIP](https://github.com/xDorade/OpenPlot/archive/refs/heads/main.zip) and extract it, or clone this repository. Install Python 3.10 or later.
2. Double-click `Start_OpenPlot.command` in the extracted folder. The launcher creates a local virtual environment and installs Bleak on first use, which requires internet access. Keep Terminal open.
3. In the browser, choose **Open SVG** and select [Test_20mm.svg](Test_20mm.svg). Check for a 20 mm square with a 10 mm circular opening. Click **Simulate paths**. With one pass, the circle should run first and the total should be about 111.4 mm.
4. Choose **Save cut plan** for simulation or **Save cut SVG** for manual import. Close the local server with Control+C in Terminal.

To run the editor without installing Bluetooth dependencies, open Terminal in the project folder and run `python3 -m openplot.studio`. Planning runs locally. The server binds to 127.0.0.1. Bluetooth actions require Bleak and macOS Bluetooth permission.

## What the outputs mean

| Output | Use | Limits |
| --- | --- | --- |
| Cut plan JSON | Ordered contour points in mm, including repeats | Origin at top left, Y down |
| Cut SVG | Vector artwork with page dimensions | Omits mat position, pass count and machine settings |
| XYZ G-code | Experimental file for separate compatible controllers | Bottom-left origin, Y up. Never send this file to a Joy 2. Verify travel, axes, clearance and feeds in a simulator before use. |
| Design Space test | Opens Finder and the separately installed app with a fixed sample ready for manual import | Ignores the current drawing. No automatic job submission. |

Start with simple static SVG paths under 3 MB. Convert text and shapes to closed paths and flatten transforms. Use a viewBox and absolute M commands for subpaths. Intersecting paths, clipping and custom styling may produce incorrect results. The 114 × 165 mm mat is a planning area. Physical margins and blade offset are not calibrated.

## Run the simulator

From the repository root, run `python3 simulator.py` for a 20 mm square without a hole, or `python3 simulator.py "/path/to/OpenPlot_Plan.json"` for your saved plan. The simulator writes a local report with completion, cancellation and connection-loss scenarios. The default square has an 80 mm perimeter and 8 seconds of ideal cutting time at 600 mm/min.

## Development

- [Architecture and test commands](docs/architecture.md)
- [Contributing and privacy](CONTRIBUTING.md)
- [Roadmap](ROADMAP.md) · [Changelog](CHANGELOG.md)

OpenPlot is an independent project. Cricut and Design Space are trademarks of their respective owners. No manufacturer software, firmware or user data is distributed here. 

## License

OpenPlot is available under the [MIT License](LICENSE).
