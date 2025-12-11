import geopandas as gpd
import rasterio

# Load permits
permits = gpd.read_file("data/processed/permits_geocoded.geojson")
print(f"Permits CRS: {permits.crs}")
print(f"Permit bounds: {permits.total_bounds}")

# Check raster
with rasterio.open("data/raw/wildfire/WHP_CO.tif") as src:
    print(f"\nRaster CRS: {src.crs}")
    print(f"Raster bounds: {src.bounds}")
    
    # Reproject permits to raster CRS
    permits_reproj = permits.to_crs(src.crs)
    print(f"\nPermits in raster CRS: {permits_reproj.total_bounds}")
    
    # Check if permits fall within raster bounds
    raster_bbox = src.bounds
    permit_bbox = permits_reproj.total_bounds
    
    print(f"\nPermits within raster bounds?")
    print(f"  X: {permit_bbox[0]} to {permit_bbox[2]} (raster: {raster_bbox.left} to {raster_bbox.right})")
    print(f"  Y: {permit_bbox[1]} to {permit_bbox[3]} (raster: {raster_bbox.bottom} to {raster_bbox.top})")
