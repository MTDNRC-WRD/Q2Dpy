# **AutoRAS**

#### Automated HECRAS unsteady-flow model calibration, rating curve generation, and inundation area shapefile generator.

## Installation
#### conda create -n ras python=3.9
#### conda activate ras
#### conda install requests scipy rasterio shapely pathlib 
#### pip install gdal geopandas pandas numpy pywin32 nbformat h5py
##### note: gdal requires an additional microsoft package, this is only needed for exporting shapefiles and GeoJSONs
##### https://visualstudio.microsoft.com/visual-cpp-build-tools/

## Use
#### Copy .config file to Master_Script
#### Run from .main
