import asyncio
import unittest
from openplot.link import Link

class Mock:
    services=[]
    def __init__(self,dev,timeout,disconnected_callback):
        self.callback=disconnected_callback
        self.is_connected=False
    async def connect(self): self.is_connected=True
    async def disconnect(self):
        self.is_connected=False
        self.callback(self)

class Tests(unittest.IsolatedAsyncioTestCase):
    async def test_disconnect(self):
        l=Link()
        await l.connect(None,Mock)
        self.assertTrue(l.status()['active'])
        await l.close()
        self.assertEqual(l.losses,0)
    async def test_loss(self):
        l=Link()
        await l.connect(None,Mock)
        c=l.client
        c.is_connected=False
        self.assertFalse(l.status()['active'])
        await l.connect(None,Mock)
        c.callback(c)
        self.assertEqual(l.losses,1)
        self.assertTrue(l.status()['active'])
        await l.close()
    async def test_failure(self):
        class Bad(Mock):
            async def connect(self): raise ConnectionError
        l=Link()
        with self.assertRaises(ConnectionError): await l.connect(None,Bad)
        self.assertFalse(l.status()['active'])

    async def test_timeout_log(self):
        from unittest.mock import patch
        l=Link()
        await l.connect(None,Mock)
        l.started=100
        with patch("openplot.link.monotonic",return_value=130.2):
            l.lost(l.client)
        self.assertEqual(l.status()['seconds'],30.2)
        self.assertEqual(l.events[-1]['event'],'Dropped')

    async def test_read(self):
        from unittest.mock import AsyncMock,patch
        l=Link()
        await l.connect(None,Mock)
        c=l.client
        c.read_gatt_char=AsyncMock(return_value=b'example')
        with patch("openplot.link.asyncio.sleep",side_effect=[None,asyncio.CancelledError]):
            with self.assertRaises(asyncio.CancelledError): await l.monitor(c)
        c.read_gatt_char.assert_awaited_once_with('00002a29-0000-1000-8000-00805f9b34fb')
        await l.close()
