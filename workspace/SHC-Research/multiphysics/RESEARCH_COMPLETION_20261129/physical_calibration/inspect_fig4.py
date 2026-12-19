from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import label
p=Path(__file__).with_name("ao5c09864_0004.jpg")
a=np.array(Image.open(p).convert("RGB"),dtype=int)
print("dims",a.shape)
m=a.max(axis=2)<90
print("rows", sorted(enumerate(m.sum(axis=1)),key=lambda x:-x[1])[:12])
print("cols", sorted(enumerate(m.sum(axis=0)),key=lambda x:-x[1])[:12])
# The four-pixel stems immediately above the lower spine identify major ticks.
for j in range(379,389): print("row",j,np.flatnonzero(m[j,74:616])+74)
print("left y ticks", np.flatnonzero(m[:,89]))
