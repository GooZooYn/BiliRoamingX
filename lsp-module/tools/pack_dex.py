import os
import sys
import zipfile

source, dex, output = sys.argv[1:4]
with zipfile.ZipFile(source) as zin, zipfile.ZipFile(output, 'w') as zout:
    for info in zin.infolist():
        zout.writestr(info, zin.read(info.filename))
    zout.write(dex, 'classes.dex', compress_type=zipfile.ZIP_DEFLATED)
print('wrote', output, os.path.getsize(output))