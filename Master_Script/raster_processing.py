"""Depreciated module, see shape_export.py"""

from pathlib import Path

# from osgeo import gdal
import geopandas as gpd
import pandas as pd
import rasterio as rio

## Note: csv fields must be set as id, x, y, z ##

# TODO
# call template raster to define coordine system, look at shape export

GIS_DIRECTORY = Path(r'S:\Water_Management\Site Models\43B 05990 Mill Cr nr Emigrant\HECRAS\GIS')
TEMPLATE_RASTER = Path(r'C:\Users\CND367\Downloads\template.tif')

PROCESS_DTM = False
RAW_DTM_PATH = Path.joinpath(GIS_DIRECTORY, 'raw_raster.tif')
OUTPUT_DTM = '20cm_DTM.tif'
NO_DATA_VALUE = -9999

PROCESS_XY = True
CRS = 'EPSG:6514'
XYZ_DATA = Path.joinpath(GIS_DIRECTORY, 'hwm_ref.csv')
OUTPUT_SHP = 'hwm.shp'

if PROCESS_DTM is True:
    raster_temp = rio.open(TEMPLATE_RASTER)
    raster_raw = rio.open(RAW_DTM_PATH)

    with rio.open(
            Path.joinpath(GIS_DIRECTORY, OUTPUT_DTM), 'w',
            driver="GTiff",
            crs=CRS,
            transform=raster_temp.transform,
            nodata=NO_DATA_VALUE,
            dtype=rio.float32,
            count=1,
            width=raster_raw.width,
            height=raster_raw.height) as dst:
        dst.write(raster_raw, indexes=1)

if PROCESS_XY is True:
    output_path = str(Path.joinpath(GIS_DIRECTORY, OUTPUT_SHP))
    df = pd.read_csv(XYZ_DATA)
    geo = gpd.points_from_xy(df['x'], df['y'], df['z'], crs=CRS)
    gdf = gpd.GeoDataFrame(df, geometry=geo)
    gdf.to_file(filename=output_path, driver='ESRI Shapefile')
    print('shapefile saved :)')

# # Alternative rasterize method using gdal ##
# if PROCESS_DTM is True:
#     # open dataset to read, and get a numpy array
#     ds = gdal.Open(RAW_DTM_PATH)
#     myarray = ds.GetRasterBand(1).ReadAsArray()
#     # modify numpy array to mask values
#     myarray[myarray == NO_DATA_VALUE] = 0
#     # open output dataset, which is a copy of original
#     driver = gdal.GetDriverByName('GTiff')
#     ds_out = driver.CreateCopy(Path.joinpath(GIS_DIRECTORY, OUTPUT_DTM), ds)
#     # write the modified array to the raster
#     ds_out.GetRasterBand(1).WriteArray(myarray)
#     # set the NoData metadata flag
#     ds_out.GetRasterBand(1).SetNoDataValue(0)
#     # clear the buffer, and ensure file is written
#     ds_out.FlushCache()
