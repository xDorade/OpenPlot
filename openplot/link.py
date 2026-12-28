import asyncio
from time import monotonic
from .check import inspect_device
from .diagnose import describe_services

class Link:
    def __init__(self):
        self.client=None
        self.state="Disconnected"
        self.info={}
        self.started=None
        self.losses=0
        self.task=None
        self.events=[]
        self.duration=0

    def record(self,event):
        self.duration=round(monotonic()-self.started,2) if self.started is not None else 0
        self.events.append(dict(seconds=self.duration,event=event))
        self.events=self.events[-100:]

    def stop_monitor(self):
        if self.task and self.task is not asyncio.current_task(): self.task.cancel()
        self.task=None

    async def monitor(self,c):
        while c is self.client:
            await asyncio.sleep(10)
            if c is not self.client: return
            if not c.is_connected:
                self.lost(c)
                return
            try:
                await asyncio.wait_for(c.read_gatt_char("00002a29-0000-1000-8000-00805f9b34fb"),4)
                if c is self.client: self.record("Manufacturer read")
            except Exception as exc:
                if c is self.client: self.record("Read error "+type(exc).__name__)


    def lost(self,client):
        if client is self.client:
            self.record("Dropped")
            self.stop_monitor()
            self.client=None
            self.state="Connection lost"
            self.losses+=1

    def status(self):
        if self.client and self.state=="Connected" and not self.client.is_connected:
            self.lost(self.client)
        return dict(state=self.state,active=self.client is not None,losses=self.losses,
                    seconds=int(monotonic()-self.started) if self.started and self.client else self.duration,events=self.events,
                    info=self.info if self.state=="Connected" else {})

    async def connect(self,dev,factory):
        if self.client: raise RuntimeError("Already connected")
        c=factory(dev,timeout=20,disconnected_callback=self.lost)
        self.client=c
        self.started=None
        self.events=[]
        self.record("Connection attempt")
        self.state="Connecting …"
        try:
            await asyncio.wait_for(c.connect(),25)
            self.started=monotonic()
            self.state="Reading device information …"
            result=await inspect_device(c,describe_services)
            if self.client is not c or not c.is_connected: raise ConnectionError()
            self.info={k:v.get("value","—") for k,v in result["info"].items()}
            self.state="Connected"
            self.record("Connected")
            if self.info.get("manufacturer") not in (None,"—",""):
                self.task=asyncio.create_task(self.monitor(c))
            return self.status()
        except BaseException:
            if self.client is c:
                await self.close()
                self.state="Connection failed"
            raise

    async def close(self):
        if self.client: self.record("Disconnected")
        self.stop_monitor()
        c,self.client=self.client,None
        self.state="Disconnected"
        if c: await asyncio.wait_for(c.disconnect(),10)
        return self.status()
