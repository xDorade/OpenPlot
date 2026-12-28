from simulator import square,run
import unittest
class Test(unittest.TestCase):
    def test_square(self):
        r=run(square())
        self.assertEqual((r['state'],r['cut_mm'],r['ideal_seconds']),('EJECTED',80,8))
    def test_stop(self):
        for state in ('ABORTED','DISCONNECTED'):
            r=run(square(),state)
            self.assertEqual((r['state'],r['segments'],r['cut_mm']),(state,2,40))
    def test_invalid(self):
        for x in (115,-1,float('nan'),True):
            p=square()
            p['paths'][0][2][0]=x
            with self.assertRaises(ValueError):run(p)
    def test_open(self):
        p=square()
        p['paths'][0].pop()
        with self.assertRaises(ValueError):run(p)
