#!/usr/bin/env python3
"""Derive the sample-bound native patch from the ORIGINAL sample library.

Usage: python patches/v925/make_native_lib.py <project-root> [output-file]
Output defaults to work/v925/native-investigation/libbiliroamingx.A.so.
Only the four bytes at file offset 0x14550 change; all bytes are hash-checked.
"""
from pathlib import Path
import hashlib, sys

root = Path(sys.argv[1]).resolve()
sample = root / 'samples/Bili-v9.25.0-x1.28.8@bb_show.apk'
out = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else root / 'work/v925/native-investigation/libbiliroamingx.A.so'
original_sha = 'f982628fbd24bf8ad2077a41751b32bf4ec1f7cfd1863e6912281d9cb4bdabde'
patched_sha = 'feb289df9cd9c59de052df4744bc97c544e20dd57a5a73b8c75599f75b89d75b'
offset = 0x14550
before = bytes.fromhex('f4031f2a')  # AArch64 mov w20, wzr
after = bytes.fromhex('34008052')   # AArch64 mov w20, #1
import zipfile
with zipfile.ZipFile(sample) as z:
    raw = bytearray(z.read('lib/arm64-v8a/libbiliroamingx.so'))
actual = hashlib.sha256(raw).hexdigest()
assert actual == original_sha, ('unexpected source library', actual)
assert len(raw) == 193208 and raw[offset:offset+4] == before, 'unexpected bytes at target offset'
raw[offset:offset+4] = after
assert hashlib.sha256(raw).hexdigest() == patched_sha, 'patched hash mismatch'
out.parent.mkdir(parents=True, exist_ok=True)
out.write_bytes(raw)
print('wrote', out, len(raw), hashlib.sha256(raw).hexdigest())
try:
    from capstone import Cs, CS_ARCH_ARM64, CS_MODE_ARM
    for label, data in [('before', bytes(before)), ('after', bytes(after))]:
        ins = next(Cs(CS_ARCH_ARM64, CS_MODE_ARM).disasm(data, 0))
        print(label, ins.mnemonic, ins.op_str)
except ImportError:
    print('capstone optional: skipped disassembly check')
