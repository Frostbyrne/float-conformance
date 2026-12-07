# numpy: np.float32(str) / np.array([str]).astype(np.float32) round twice
# (decimal -> float64 -> float32), giving wrong float32 results near halfway points.
import numpy as np
cases = [
    ("1.0000000596046447753906251", 0x3f800001),   # just above 1 + 2^-24
    ("3.4028235677973366e38",       0x7f7fffff),   # just below FLT_MAX + ulp/2
    ("7.0064923216240854e-46",      0x00000001),   # just above 2^-150
]
np.seterr(over="ignore")
for s, want in cases:
    got = int(np.float32(s).view(np.uint32))
    got2 = int(np.array([s]).astype(np.float32).view(np.uint32)[0])
    print(f"{s:30} np.float32 0x{got:08x}  astype 0x{got2:08x}  correct 0x{want:08x}")
print("numpy", np.__version__)
