import geopandas as gpd
import os

shp_file = r"data/raw/MARINEFISH_PART1.shp"

print("Начинаем чтение файла. Это может занять пару минут...")

gdf = gpd.read_file(shp_file)

print(f"Успешно загружено строк: {len(gdf)}")
print(f"Количество колонок: {len(gdf.columns)}")
print("Названия колонок:", gdf.columns.tolist())

if "geometry" in gdf.columns:
    gdf_attributes = gdf.drop(columns=["geometry"])
else:
    gdf_attributes = gdf

output_file = "data/raw/marinefish_data.csv"
gdf_attributes.to_csv(output_file, index=False)
print(f"Готово! Данные сохранены в {output_file}")
