# Map And Terrain Assets

The Gazebo geographic origin and the visual/terrain map are separate pieces of the simulation.

The origin is configured in:

```text
worlds/marv_field.sdf
```

Current origin:

```text
latitude: 26.310942 deg
longitude: -98.174728 deg
elevation: 28.711437225 m
```

Reference map:

```text
https://www.google.com/maps?q=26.310942,-98.174728
```

## Google Maps

Do not bulk-download or cache Google Maps / Google Satellite tiles into this repository for offline simulation assets unless the project has a Google Maps Platform agreement that explicitly permits that use.

Google's Map Tiles API policies restrict unauthorized caching, storage, extraction, and offline use of map content. Google tiles are better treated as an online visualization layer, not as source material for committed Gazebo terrain.

## Recommended Offline Sources

For committed or reproducible offline sim assets, prefer public geospatial datasets:

- USGS 3DEP DEMs for terrain elevation
- USDA NAIP / USGS imagery for aerial orthophotos
- OpenStreetMap-derived vector data for roads and features, with proper attribution

## Gazebo Asset Plan

Use this staged approach:

1. Keep `worlds/marv_field.sdf` as the stable flat field with real WGS84 origin.
2. Add a separate terrain world when ready, such as `worlds/marv_field_terrain.sdf`.
3. Store generated local assets under `models/terrain_marv_field/`.
4. Document the source, date, resolution, coordinate reference system, and license for every imported map or terrain file.

The terrain world should not replace the flat field until vehicle spawn, sensor topics, and bridge integration remain stable.
