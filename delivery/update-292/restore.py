from pathlib import Path
import subprocess,base64,hashlib
parts=sorted(Path("delivery/update-292").glob("source-*.b64"))
data=base64.b64decode("".join(p.read_text(encoding="ascii").strip() for p in parts),validate=True)
if hashlib.sha256(data).hexdigest() != "1f247fe4efe3a8fc3c95d16f013656f4851a0b1265c03592c91bc7a1606aaef2": raise SystemExit("Source bundle checksum mismatch")
bundle=Path(".git/prefect292.bundle")
bundle.write_bytes(data)
subprocess.run(["git","fetch","--no-tags","https://github.com/bambulab/BambuStudio.git","tag","v02.09.02.62"],check=True)
subprocess.run(["git","bundle","verify",str(bundle)],check=True)
subprocess.run(["git","fetch",str(bundle),"HEAD"],check=True)
subprocess.run(["git","checkout","--detach","983353a8eba7cbf6d1091add590e5e7aef92c8c4"],check=True)
actual=subprocess.check_output(["git","rev-parse","HEAD^{tree}"],text=True).strip()
if actual != "fe7a5ba916e44c1b0f67fe436e2239518fe591ba": raise SystemExit("Reviewed source tree mismatch")
print("Verified Prefect 2.9.2 source: 983353a8eba7cbf6d1091add590e5e7aef92c8c4",actual)
