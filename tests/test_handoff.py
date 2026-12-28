import unittest
from unittest.mock import patch,AsyncMock
from pathlib import Path
import tempfile
from openplot import handoff as h

class HandoffTest(unittest.IsolatedAsyncioTestCase):
    async def test_order(self):
        link=AsyncMock()
        with patch.object(h,'prepare',side_effect=lambda: link.close.assert_awaited_once()):
            await h.handoff(link)
    async def test_fail_closed(self):
        link=AsyncMock()
        link.close.side_effect=TimeoutError()
        with patch.object(h,'prepare') as prep:
            with self.assertRaises(TimeoutError): await h.handoff(link)
            prep.assert_not_called()
    def test_file(self):
        with tempfile.TemporaryDirectory() as d,patch.object(h.sys,'platform','darwin'),patch.object(h,'mkdtemp',return_value=d),patch.object(h.subprocess,'run') as run:
            r=h.prepare()
            self.assertEqual(Path(r['file']).read_bytes(),Path('Test_20mm.svg').read_bytes())
            self.assertEqual(run.call_count,2)
            self.assertEqual(run.call_args.args[0],['/usr/bin/open','-a','Cricut Design Space'])
