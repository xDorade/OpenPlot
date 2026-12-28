import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace as N
import unittest
from openplot.diagnose import describe_services, select_devices, save_report


class DiagnoseTests(unittest.TestCase):
    def test_filter(self):
        def pair(name, advname):
            return N(name=name, address="private"), N(local_name=advname)
        found = {"a": pair(None, "Joy 2-123"), "b": pair("Mouse", None)}
        self.assertEqual(len(select_devices(found)), 1)
        self.assertEqual(len(select_devices(found, True)), 2)

    def test_services(self):
        char = N(uuid="char", description="Test", properties=["write", "read"],
                 descriptors=[N(uuid="desc")])
        service = N(uuid="service", description="Test", characteristics=[char])
        self.assertEqual(describe_services([service])[0]["characteristics"][0],
                         {"uuid":"char","description":"Test",
                          "properties":["read","write"],"descriptors":["desc"]})

    def test_save(self):
        with TemporaryDirectory() as directory:
            result = save_report({"status":"ok"}, Path(directory))
            self.assertEqual(json.loads(result.read_text()), {"status":"ok"})


if __name__ == "__main__":
    unittest.main()
