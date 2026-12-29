"""Labuan Bajo relief for the page. Source: AWS Terrain Tiles (Mapzen terrarium), here NASA SRTM. Reads h.npy from fetch.py, writes ../web/relief.png: red and green = height in 0.1 m plus 10 m, blue = distance to shore over the sea."""
import numpy as np, sys
from PIL import Image
from scipy.ndimage import median_filter, distance_transform_edt, gaussian_filter, label
H = np.load(sys.argv[1]); bad = (H < -200) | (H > 2500); H[bad] = 0; m = median_filter(H, 7); H = np.where((abs(H-m) > 120) | bad, m, H); H[:, 1605:1632] = np.where(abs(H-median_filter(H, 15))[:, 1605:1632] > 25, median_filter(H, 15)[:, 1605:1632], H[:, 1605:1632])
land = H > .8; L, n = label(land); size = np.bincount(L.ravel()); land &= size[L] >= 5; H = gaussian_filter(np.where(land, np.maximum(H, 4.), -6.), .55); H = .5*H+.5*gaussian_filter(H, .9)          # smooth contour at sea level
d = distance_transform_edt(~land)*37.8; q = np.round(np.clip(H+10, 0, 6000)*10).astype(int); Image.fromarray(np.stack([q >> 8, q & 255, np.clip(d/12, 0, 255).astype(int)], -1).astype('uint8')).save(sys.argv[2], optimize=False); print(H.max(), land.mean())
