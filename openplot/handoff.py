"""Local handoff of the fixed test SVG. No device commands or UI automation."""
import sys
import subprocess
from pathlib import Path
from tempfile import mkdtemp
import shutil

def prepare():
    if sys.platform != "darwin":
        raise RuntimeError("File preparation requires macOS.")
    folder = Path(__file__).resolve().parent.parent
    dest = Path(mkdtemp(prefix="Test-",dir=folder))/"Test_20mm.svg"
    shutil.copyfile(folder/"Test_20mm.svg",dest)
    messages=[]
    for args,message in [
        (["/usr/bin/open","-R",str(dest)],"Finder could not reveal the file."),
        (["/usr/bin/open","-a","Cricut Design Space"],"Open Cricut Design Space manually.")]:
        try:
            subprocess.run(args,check=True,timeout=10,capture_output=True)
        except (OSError,subprocess.SubprocessError):
            messages.append(message)
    return dict(file=str(dest),warnings=messages)

async def handoff(link):
    await link.close()
    return prepare()
