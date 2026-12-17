from pathlib import Path
import hashlib,base64,sys,tarfile,urllib.request,io
import platform
if sys.platform != 'win32' or platform.machine().lower() not in ('amd64','x86_64'):
    sys.exit('Install the native ocr CLI on PATH for this platform.')
data=urllib.request.urlopen("https://registry.npmjs.org/@alibaba-group/ocr-win32-x64/-/ocr-win32-x64-1.14.14.tgz",timeout=90).read()
if base64.b64encode(hashlib.sha512(data).digest()).decode()!="syOGRF45JJKOcovNl+oAA6tGtU/r50nHpofD07mRfGBPGkMhT4LSFKGXcOOOvdA6dIo2TrNFgvutPNLt/FV4zA==":raise ValueError('integrity mismatch')
with tarfile.open(fileobj=io.BytesIO(data)) as z:
 b=next(m for m in z if m.isfile() and m.name.endswith('.exe'))
 dest=Path(__file__).resolve().parents[1]/'.tools/ocr.exe'
 dest.parent.mkdir(exist_ok=True)
 dest.write_bytes(z.extractfile(b).read())
