"""
Download and clip CO-WRA Forest Assets Risk raster (Workflow A).

Requirements:
    pip install requests rasterio geopandas shapely

Inputs:
    - IMAGE_SERVER_URL: ArcGIS ImageServer REST endpoint
    - municipalities.geojson: polygon layer covering your Boulder-area municipalities

Outputs:
    - data/raw/wildfire/boulder_forest_assets_risk.tif
"""

from pathlib import Path

import geopandas as gpd
import rasterio
from rasterio.io import MemoryFile
from rasterio.mask import mask
import requests

# ---- CONFIG ----

IMAGE_SERVER_URL = (
    "https://tiledimageservices3.arcgis.com/unh8qj8OkZd7wlfi/arcgis/rest/services/"
    "ForestAssetsRisk_COWRA22_TIL/ImageServer"
)

PROJECT_ROOT = Path(
    "/Users/williamaldridge/Documents/College/03_WGU_MSDA_DE/"
    "WGU_D610/boulder-wildfire-permit-analysis"
)

BOUNDARY_PATH = PROJECT_ROOT / "data/raw/boundaries/municipalities.geojson"
OUT_RASTER_PATH = PROJECT_ROOT / "data/raw/wildfire/boulder_forest_assets_risk.tif"

EXPORT_WIDTH = 4000
EXPORT_HEIGHT = 4000
EXPORT_FORMAT = "tiff"   # fall back to "png" if this still fails


def get_service_info():
    params = {"f": "json"}
    resp = requests.get(IMAGE_SERVER_URL, params=params, timeout=60)
    resp.raise_for_status()
    return resp.json()


def export_image(bbox, bbox_sr, width, height, img_format):
    """Call exportImage on the ImageServer and return the image bytes."""
    export_url = IMAGE_SERVER_URL.rstrip("/") + "/exportImage"
    params = {
        "f": "json",
        "bbox": ",".join(map(str, bbox)),      # xmin,ymin,xmax,ymax
        "bboxSR": bbox_sr,                     # numeric WKID
        "imageSR": bbox_sr,                    # same as service
        "size": f"{width},{height}",
        "format": img_format,                  # "tiff" or "png"
        "transparent": "false",
    }
    r = requests.get(export_url, params=params, timeout=300)
    r.raise_for_status()
    data = r.json()
    if "href" not in data:
        raise RuntimeError(f"No href in exportImage response: {data}")
    img_url = data["href"]
    img_resp = requests.get(img_url, timeout=600)
    img_resp.raise_for_status()
    return img_resp.content


def reproject_boundary_to_service(boundary_gdf, service_epsg):
    if boundary_gdf.crs is None:
        raise ValueError("Boundary GeoDataFrame has no CRS set.")
    if boundary_gdf.crs.to_epsg() != service_epsg:
        boundary_gdf = boundary_gdf.to_crs(epsg=service_epsg)
    return boundary_gdf


def main():
    OUT_RASTER_PATH.parent.mkdir(parents=True, exist_ok=True)

    # 1. Service extent and CRS
    info = get_service_info()
    full_extent = info.get("extent") or info.get("initialExtent") or info.get("fullExtent")
    if not full_extent:
        raise RuntimeError("Could not determine service extent from JSON.")

    xmin = full_extent["xmin"]
    ymin = full_extent["ymin"]
    xmax = full_extent["xmax"]
    ymax = full_extent["ymax"]

    wkid = (
        full_extent.get("spatialReference", {}).get("latestWkid")
        or full_extent.get("spatialReference", {}).get("wkid")
    )
    if wkid is None:
        raise RuntimeError("Could not determine service WKID from JSON.")
    bbox_sr = wkid

    print(f"Service extent: {xmin}, {ymin}, {xmax}, {ymax} (WKID {bbox_sr})")

    # 2. Load municipalities and use as clip geometry
    if not BOUNDARY_PATH.exists():
        raise FileNotFoundError(
            f"Boundary file not found: {BOUNDARY_PATH}.\n"
            "Ensure municipalities.geojson is in data/raw/boundaries/."
        )

    gdf = gpd.read_file(BOUNDARY_PATH)
    print(f"Loaded municipalities: {len(gdf)} feature(s); CRS={gdf.crs}")
    print(f"Columns: {list(gdf.columns)}")

    # Use all municipalities
    boulder = gdf.copy()

    # 3. Reproject boundary to service CRS
    boulder_srv = reproject_boundary_to_service(boulder, service_epsg=bbox_sr)
    # Use union_all() instead of deprecated unary_union
    union_geom = boulder_srv.geometry.union_all()
    boulder_geom = [union_geom.__geo_interface__]

    # 4. Export full-extent image (clip locally)
    bbox = [xmin, ymin, xmax, ymax]
    print("Requesting exportImage from ImageServer...")
    img_bytes = export_image(
        bbox=bbox,
        bbox_sr=bbox_sr,
        width=EXPORT_WIDTH,
        height=EXPORT_HEIGHT,
        img_format=EXPORT_FORMAT,
    )
    print(f"Downloaded {len(img_bytes)} bytes from ImageServer.")

    # 5. Clip raster
    with MemoryFile(img_bytes) as memfile:
        with memfile.open() as src:
            print(f"Raster CRS: {src.crs}, size: {src.width} x {src.height}")
            out_image, out_transform = mask(
                src,
                boulder_geom,
                crop=True,
                nodata=0,
            )
            out_meta = src.meta.copy()

    out_meta.update(
        {
            "driver": "GTiff",
            "height": out_image.shape[1],
            "width": out_image.shape[2],
            "transform": out_transform,
        }
    )

    with rasterio.open(OUT_RASTER_PATH, "w", **out_meta) as dst:
        dst.write(out_image)

    print(f"✓ Saved clipped raster to {OUT_RASTER_PATH}")


if __name__ == "__main__":
    main()
