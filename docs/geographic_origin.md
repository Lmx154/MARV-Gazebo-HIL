# Geographic Origin

Gazebo NavSat data depends on the world geographic origin.

The origin is configured in:

```text
worlds/marv_field.sdf
```

Current origin:

```text
surface model: EARTH_WGS84
world frame orientation: ENU
latitude: 26.310942 deg
longitude: -98.174728 deg
elevation: 28.711437225 m
```

This origin is the requested MARV test coordinate. The elevation was queried from the USGS Elevation Point Query Service and should be replaced with a surveyed launch-site value when available.

Reference map:

```text
https://www.google.com/maps?q=26.310942,-98.174728
```

## How To Choose The Origin

Pick one surveyed point in the real test area and treat it as Gazebo world `(0, 0, 0)`.

Recommended:

- latitude: WGS84 latitude of the launch point, in decimal degrees
- longitude: WGS84 longitude of the launch point, in decimal degrees
- elevation: launch point altitude above mean sea level, in meters
- world frame orientation: `ENU`

## Coordinate Meaning

With `world_frame_orientation` set to `ENU`:

- Gazebo `+X` is east
- Gazebo `+Y` is north
- Gazebo `+Z` is up

The NavSat system converts the vehicle's local Gazebo pose into latitude, longitude, and altitude relative to this origin.

## Startup Requirement

The default `marv_field` world includes `marv_f450` at world startup. This is intentional: in this Gazebo setup, a NavSat sensor that is dynamically spawned after the world starts may publish only headers. Keeping the vehicle in the world file lets the NavSat system attach position updates during startup.

## Bridge Contract

The bridge should not invent GPS coordinates. It should forward the Gazebo NavSat topic:

```text
/world/marv_field/model/marv_f450/link/base_link/sensor/navsat_sensor/navsat
```

If latitude and longitude are zero or missing, validate the world origin first.
