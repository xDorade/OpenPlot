import unittest, asyncio
from types import SimpleNamespace as N
from openplot.check import *
from openplot.diagnose import describe_services

class Fake:
    def __init__(self,*args,**kwargs):
        self.services = [N(uuid=DIS,description="",characteristics=[
            N(uuid="0000"+code+DIS[8:],description="",properties=["read"],descriptors=[])
            for code in [*FIELDS,"2a25","2a23"]])]
        self.reads=[]
    async def __aenter__(self): return self
    async def __aexit__(self,*args): pass
    async def read_gatt_char(self,c):
        self.reads.append(c.uuid[4:8])
        if c.uuid[4:8]=="2a27": raise TimeoutError
        return b"sample\x00"

class Check(unittest.TestCase):
    def test_allowed(self):
        f=Fake()
        r=asyncio.run(inspect_device(f,describe_services))
        self.assertEqual(f.reads,["2a29","2a24","2a27","2a26","2a28"])
        self.assertEqual(r["info"]["hardware"]["status"],"error")
        self.assertEqual(r["info"]["firmware"]["value"],"sample")
    def test_retry(self):
        seq=iter([False,True,False])
        def factory(*args,**kwargs):
            if next(seq): raise ConnectionError
            return Fake()
        stats=summary(asyncio.run(repeat(None,factory,describe_services,pause=0)))
        self.assertEqual(stats["connections"],2)
        self.assertEqual(stats["info"]["model"]["reads"],2)
        self.assertEqual(stats["uart_profiles_complete"],0)
    def test_missing(self):
        f=Fake()
        f.services=[]
        self.assertEqual(asyncio.run(inspect_device(f,describe_services))["info"]["model"]["status"],"unavailable")
