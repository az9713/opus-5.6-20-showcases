# Sources

All files below were downloaded for this film. No account and no key was used. Each download has its own folder in `dl/`.

## Elevation data
Address: `https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png` (AWS Terrain Tiles, "Terrarium" format, made by Mapzen, now a Linux Foundation project; hosted in the AWS Open Data program). `dem.py` joins the tiles into one `near.npz` and one `far.npz` for each area. The PNG tiles are not kept.

| Folder | Place | Zoom near / far | Main data below the tiles |
|---|---|---|---|
| `dl/dem-canyon` | Marble Canyon, Arizona, USA (36.800 N, 111.640 W) | 14 / 11 | USGS 3DEP / NED |
| `dl/dem-autumn` | White River valley, Vermont, USA (43.875 N, 72.810 W) | 14 / 11 | USGS 3DEP / NED |
| `dl/dem-winter` | Elk Mountains, Colorado, USA (38.960 N, 106.990 W) | 14 / 11 | USGS 3DEP / NED |
| `dl/dem-glacier` | Great Aletsch glacier, Switzerland (46.500 N, 8.040 E) | 13 / 11 | EU-DEM, SRTM |
| `dl/dem-lake` | Lake Garda, Italy (45.780 N, 10.840 E) | 12 / 10 | EU-DEM, SRTM |

Licence: the tiles are free to use with attribution (https://github.com/tilezen/joerd/blob/master/docs/attribution.md). Attribution lines that apply:
- 3DEP (formerly NED) and global GMTED2010 and SRTM terrain data courtesy of the U.S. Geological Survey.
- Produced using Copernicus data and information funded by the European Union - EU-DEM layers.
- Austria terrain data (c) offene Daten Oesterreichs - Digitales Gelaendemodell (DGM) Oesterreich (possible part of the far area of Lake Garda).
- Global ETOPO1 terrain data: U.S. National Oceanic and Atmospheric Administration (possible part of the tile set).

The list of the main data for each area comes from the published coverage of the tile set. I did not read the source flag of each single tile.

## Textures and skies (Poly Haven, licence CC0 1.0, https://polyhaven.com/license)
| Folder | Authors | Page | Files |
|---|---|---|---|
| `dl/overcast_soil_puresky` | Jarod Guest, Sergej Majboroda | https://polyhaven.com/a/overcast_soil_puresky | https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/8k/overcast_soil_puresky_8k.hdr |
| `dl/table_mountain_1_puresky` | Greg Zaal, Jarod Guest | https://polyhaven.com/a/table_mountain_1_puresky | https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/8k/table_mountain_1_puresky_8k.hdr |
| `dl/kloofendal_48d_partly_cloudy_puresky` | Greg Zaal, Jarod Guest | https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky | https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/8k/kloofendal_48d_partly_cloudy_puresky_8k.hdr |
| `dl/aerial_grass_rock` | Rob Tuytel | https://polyhaven.com/a/aerial_grass_rock | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/aerial_grass_rock/aerial_grass_rock_diff_2k.jpg<br>https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/aerial_grass_rock/aerial_grass_rock_disp_2k.jpg |
| `dl/aerial_rocks_02` | Rob Tuytel | https://polyhaven.com/a/aerial_rocks_02 | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/aerial_rocks_02/aerial_rocks_02_diff_2k.jpg<br>https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/aerial_rocks_02/aerial_rocks_02_disp_2k.jpg |
| `dl/aerial_ground_rock` | Rob Tuytel | https://polyhaven.com/a/aerial_ground_rock | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/aerial_ground_rock/aerial_ground_rock_diff_2k.jpg<br>https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/aerial_ground_rock/aerial_ground_rock_disp_2k.jpg |
| `dl/dirt_aerial_03` | Rob Tuytel | https://polyhaven.com/a/dirt_aerial_03 | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/dirt_aerial_03/dirt_aerial_03_diff_2k.jpg<br>https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/dirt_aerial_03/dirt_aerial_03_disp_2k.jpg |
| `dl/cliff_side` | James Ray Cock, Jenelle van Heerden, Dario Barresi | https://polyhaven.com/a/cliff_side | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/cliff_side/cliff_side_diff_2k.jpg<br>https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/cliff_side/cliff_side_disp_2k.jpg |
| `dl/rock_face_03` | Dario Barresi, Rico Cilliers | https://polyhaven.com/a/rock_face_03 | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/rock_face_03/rock_face_03_diff_2k.jpg<br>https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/rock_face_03/rock_face_03_disp_2k.jpg |
| `dl/denim_fabric` | Rob Tuytel | https://polyhaven.com/a/denim_fabric | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/denim_fabric/denim_fabric_diff_2k.jpg<br>https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/denim_fabric/denim_fabric_disp_2k.jpg |
| `dl/snow_02` | Rob Tuytel | https://polyhaven.com/a/snow_02 | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/snow_02/snow_02_diff_2k.jpg<br>https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/snow_02/snow_02_disp_2k.jpg |

The scripts ask `https://api.polyhaven.com` for the file addresses and the names of the authors. The requests use the generic client names `asset-fetch/1.0` and `dem-extract/1.0`.

## Font
The iron plate (invented name HALVORN) uses the font that is built into Blender (`Bfont Regular`). No font file was loaded or copied.

## Made for this film
All models, all volumes, the sea, the snow sheet, the materials and the sound are calculated by the scripts in this folder.
