from pathlib import Path
import base64
from io import BytesIO
from PIL import Image
for p in sorted(Path("results-analysis").glob("*.png")):
    with Image.open(p) as im:
        assert im.width>800 and im.height>450
        im.thumbnail((1000,700));b=BytesIO();im.convert("RGB").save(b,format="JPEG",quality=80)
        s=base64.b64encode(b.getvalue()).decode()
        for i in range(0,len(s),6000):print(f"CHART_{p.stem}_{i//6000} "+s[i:i+6000],flush=True)
print("Rendered analytical images decoded successfully.")
