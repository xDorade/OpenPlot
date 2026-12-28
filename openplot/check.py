"""Standard device information only. No machine commands."""
import asyncio
from time import monotonic

FIELDS = {"2a29":"manufacturer","2a24":"model","2a27":"hardware","2a26":"firmware","2a28":"software"}
DIS = "0000180a-0000-1000-8000-00805f9b34fb"
UART = "49535343-fe7d-4ae5-8fa9-9fafd205e455"
PROFILE = {
    "tx":"49535343-1e4d-4bd9-ba61-23c647249616",
    "rx":"49535343-8841-43f4-a8d4-ecbe34729bb3",
    "control":"49535343-4c8a-39b3-2f49-511cff073b7e"
}

def profile(services):
    entries = {c["uuid"].lower(): c["properties"] for s in services
               if s["uuid"].lower() == UART for c in s["characteristics"]}
    return {key: entries.get(uuid) for key,uuid in PROFILE.items()}

async def inspect_device(client, describe):
    services = list(client.services)
    snapshot = describe(services)
    result = {"services":snapshot, "uart_metadata":profile(snapshot), "info":{}}
    chars = {str(c.uuid).lower():c for s in services if str(s.uuid).lower()==DIS
             for c in s.characteristics}
    for code, key in FIELDS.items():
        char = chars.get("0000"+code+DIS[8:])
        if char is None or "read" not in char.properties:
            field = {"status":"unavailable"}
        else:
            try:
                raw = await asyncio.wait_for(client.read_gatt_char(char), 5)
                value = bytes(raw).decode("utf-8").strip("\x00 \r\n\t")
                field = {"status":"ok" if value else "empty","value":value}
            except Exception as exc:
                field = {"status":"error","type":type(exc).__name__}
        result["info"][key] = field
    return result

async def repeat(device, factory, describe, count=3, pause=3):
    runs = []
    for index in range(count):
        if index:
            await asyncio.sleep(pause)
        print(f"Connection {index+1}/{count} ...")
        start = monotonic()
        entry = {"attempt":index+1}
        try:
            async with factory(device,timeout=20.0) as client:
                entry["connect_ms"] = round(1000*(monotonic()-start))
                entry.update(await inspect_device(client, describe))
            entry["status"] = "ok"
        except Exception as exc:
            entry.update(status="error",error_type=type(exc).__name__)
        entry["elapsed_ms"] = round(1000*(monotonic()-start))
        runs.append(entry)
    return runs

def summary(runs):
    good = [r for r in runs if r["status"]=="ok"]
    info = {}
    for key in FIELDS.values():
        values = [r["info"][key]["value"] for r in good if r["info"][key]["status"]=="ok"]
        info[key] = {"reads":len(values),"values":sorted(set(values))}
    return {"connections":len(good),"attempts":len(runs),"info":info,
            "uart_profiles_complete":sum(all(r["uart_metadata"].values()) for r in good)}
