from pathlib import Path
from lzma import decompress
from hashlib import sha256
for line in Path('SHA256SUMS').read_text().splitlines():
    digest,name=line.split()
    data=decompress(Path(name).with_suffix('.xz').read_bytes())
    if sha256(data).hexdigest()!=digest:
        raise ValueError(name)
    print(name,digest,flush=True)
    Path(name).write_bytes(data)
