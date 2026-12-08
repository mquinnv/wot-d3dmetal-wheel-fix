# D3DMetal wheel fix for World of Tanks

A small World of Tanks mod for Mac players running the Windows client through
CrossOver or Apple's Game Porting Toolkit with the **D3DMetal** graphics
backend.

## The problem

With Improved graphics on D3DMetal, nearby tanks in battle are drawn with
their road wheels pulled out of the suspension: the wheels stand in a row
above the hull and orbit a point near the drive sprocket, turning one way
when the tank drives forward and the other way in reverse. Zooming the camera
far enough out makes it stop. The hangar is not affected, and neither are
Standard graphics or the DXMT backend (which is much slower).

Turning track physics off in the graphics settings does not help.

## What the mod does

The game stops animating a vehicle's chassis (wheel spin, suspension travel)
once the vehicle is far enough from the camera, and at that point the wheels
are drawn correctly. The mod makes the game treat every vehicle as being past
that distance all the time.

The cost: **wheels do not spin and the suspension does not flex**, on every
vehicle.

It changes nothing else. It is purely visual, reads no game state and gives
no gameplay information.

## Install

1. Download `mquinnv.d3dmetal_wheel_fix_<version>.wotmod`.
2. Copy it into `mods/<game version>/` in the game folder, for example
   `World_of_Tanks_NA/mods/2.4.2.1/`.
3. Start the game.

When it is working, `game.log` in the game folder contains:

    [d3dmetal_wheel_fix] active: chassis animation disabled at every distance

After each game update, copy the file into the new `mods/<game version>/`
folder. To remove the mod, delete the file.

## Tested with

| Game    | CrossOver | Backend  | macOS  | Mac    |
|---------|-----------|----------|--------|--------|
| 2.4.2.1 | 26.3      | D3DMetal | 27.2.1 | M4 Max |

## Build

Needs Docker. The game runs Python 2.7 and only loads compiled `.pyc` files,
so the source is compiled in a `python:2.7-slim` container.

    ./build.sh

The package is written to `dist/`. The version comes from `meta.xml`.

## How it works

`vehicle_systems.model_assembler` builds the distance limits for the chassis
animators with `shared_components.LodSettings(distance, priority)`. The mod
replaces the `shared_components` name inside `model_assembler` with a proxy
whose `LodSettings` substitutes a near-zero distance; every other attribute
is passed through, and no other module is touched.

The underlying fault is in how D3DMetal draws the animated chassis, and is
not fixed here. If a later D3DMetal or game release fixes it, remove the mod
to get the wheel and suspension animation back.
