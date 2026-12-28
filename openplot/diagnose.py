"""Read-only BLE discovery. Only standard device information reads."""
import argparse
import asyncio
import json
from datetime import datetime, timezone
from pathlib import Path
import platform
import sys
from . import __version__
from .check import repeat, summary


def label(device, adv):
    return adv.local_name or device.name or "(unnamed)"


def describe_services(services):
    return [
        {"uuid": str(service.uuid), "description": str(service.description),
         "characteristics": [
             {"uuid": str(c.uuid), "description": str(c.description),
              "properties": sorted(str(p) for p in c.properties),
              "descriptors": [str(d.uuid) for d in c.descriptors]}
             for c in service.characteristics]}
        for service in services
    ]


def select_devices(discovered, show_all=False):
    candidates = []
    for device, adv in discovered.values():
        name = label(device, adv)
        if show_all or any(word in name.casefold() for word in ("cricut", "joy", "jctr")):
            candidates.append((device, adv))
    return sorted(candidates, key=lambda x: (label(*x).casefold(), str(x[0].address)))


def save_report(report, directory):
    directory.mkdir(parents=True, exist_ok=True)
    name = datetime.now().strftime("OpenPlot_Diagnostics_%Y%m%d_%H%M%S_%f.json")
    path = directory / name
    with path.open("x", encoding="utf-8") as file:
        json.dump(report, file, indent=2, ensure_ascii=False)
        file.write("\n")
    return path


async def run(args):
    from bleak import BleakClient, BleakScanner
    report = {
        "openplot_version": __version__,
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "platform": platform.platform(),
        "python": platform.python_version(),
        "mode": "standard_device_information_only",
        "status": "scanning",
        "device": None,
        "runs": [],
    }
    try:
        print(f"Scanning for BLE devices ({args.timeout:g} seconds) ...")
        found = await BleakScanner.discover(timeout=args.timeout, return_adv=True)
        candidates = select_devices(found, args.all)
        if not candidates:
            report["status"] = "no_matching_devices"
            print("No device found. Power on the cutter, quit Design Space and retry.")
            print("If the name is unknown, retry with --all.")
            return 2
        for index, (dev, adv) in enumerate(candidates, 1):
            print(f"  {index}. {label(dev, adv)} (RSSI {adv.rssi} dBm)")
        if not sys.stdin.isatty():
            report["status"] = "interactive_selection_required"
            print("Run in an interactive terminal.")
            return 2
        while True:
            answer = input("Select your Joy 2 by number, Enter to cancel: ").strip()
            if not answer:
                report["status"] = "cancelled"
                return 0
            if answer.isdigit() and 1 <= int(answer) <= len(candidates):
                break
            print("Invalid selection.")
        dev, adv = candidates[int(answer) - 1]
        report["device"] = {
            "name": "selected BLE device", "rssi_dbm": adv.rssi,
            "advertised_service_uuids": list(adv.service_uuids or []),
            "manufacturer_company_ids": sorted(adv.manufacturer_data.keys()),
        }
        runs = await repeat(dev, BleakClient, describe_services)
        report["runs"] = runs
        stats = report["summary"] = summary(runs)
        n = stats["connections"]
        report["status"] = "ok" if n == 3 else ("partial" if n else "error")
        print(f"Successful connections: {n}/3")
        print("Complete UART profile detected:",stats["uart_profiles_complete"],"of 3")
        for key, item in stats["info"].items():
            print(key, ascii(item["values"]), f'({item["reads"]}/3)')
        if not n:
            print("Quit Design Space and check Bluetooth permissions.")
        return 0 if n else 1
    except Exception as exc:
        report["status"] = "error"
        report["error_type"] = type(exc).__name__
        report["error"] = type(exc).__name__
        print(f"Diagnostics failed: {exc}")
        print("Check Terminal Bluetooth permissions and quit Design Space on all devices.")
        return 1
    finally:
        path = save_report(report, args.output)
        print(f"Diagnostic report: {path.resolve()}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--all", action="store_true", help="Show all BLE names. Select only your own device.")
    parser.add_argument("--timeout", type=float, default=12.0, help="Scan duration in seconds (3–60).")
    parser.add_argument("--output", type=Path, default=Path("diagnostics"))
    args = parser.parse_args()
    if not 3 <= args.timeout <= 60:
        parser.error("--timeout must be between 3 and 60.")
    try:
        return asyncio.run(run(args))
    except ModuleNotFoundError as exc:
        if exc.name == "bleak":
            print("Bleak is missing. Run Start_OpenPlot.command first.", file=sys.stderr)
            return 1
        raise
    except KeyboardInterrupt:
        print("\nCancelled.")
        return 130


if __name__ == "__main__":
    sys.exit(main())
