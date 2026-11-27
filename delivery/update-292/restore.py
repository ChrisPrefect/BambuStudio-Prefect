from pathlib import Path
import subprocess,base64,hashlib
parts=sorted(Path("delivery/update-292").glob("source-*.b64"))
data=base64.b64decode("".join(p.read_text(encoding="ascii").strip() for p in parts),validate=True)
if hashlib.sha256(data).hexdigest() != "b039faae62af5df5a6d6f48314a9b02f099d09a55fd2a5238b6e871c223fa3b1": raise SystemExit("Source bundle checksum mismatch")
bundle=Path(".git/prefect292.bundle")
bundle.write_bytes(data)
subprocess.run(["git","fetch","--no-tags","https://github.com/bambulab/BambuStudio.git","tag","v02.09.02.62"],check=True)
subprocess.run(["git","bundle","verify",str(bundle)],check=True)
subprocess.run(["git","fetch",str(bundle),"HEAD"],check=True)
subprocess.run(["git","checkout","--detach","2c73be58094f083f745e15dba8bf7da2ee98d33c"],check=True)
actual=subprocess.check_output(["git","rev-parse","HEAD^{tree}"],text=True).strip()
if actual != "4b280e4a354e1744bb6921eac71e57dbf598a0db": raise SystemExit("Reviewed source tree mismatch")
print("Verified Prefect 2.9.2 source: 2c73be58094f083f745e15dba8bf7da2ee98d33c",actual)
