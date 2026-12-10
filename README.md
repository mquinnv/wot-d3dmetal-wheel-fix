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

The game animates road wheels and suspension only within a set distance of
the camera, and beyond that distance the wheels are drawn correctly. The mod
reduces that animation distance to almost zero for road wheels, track nodes
and some suspension setups (including the suspension of wheeled vehicles).

The cost: **road wheels do not spin and the suspension does not flex**.
Tracks are still drawn and still scroll.

The mod is active whenever it is installed, on **any** graphics backend: it
does not detect D3DMetal. If you play on Windows, or on a Mac with DXVK or
DXMT, you do not need it.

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
folder. Modpack installers (Aslain's, for example) can clear that folder, so
copy it again after running one. To remove the mod, delete the file.

If you have 1.0.0 installed, delete it when you add 1.0.1.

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

The chassis animators get their limits from
`shared_components.LodSettings(maxLodDistance, maxPriority)`. Those are built
in `vehicle_systems.model_assembler` and, for vehicles whose definition
carries its own chassis `lodSettings` (mostly wheeled and siege-mode
vehicles), in `items.readers.shared_readers`. In those two modules only, the
mod replaces the `shared_components` name with a proxy whose `LodSettings`
substitutes a near-zero distance and a priority cap of 0, but only when it
is called from one of the chassis builders (wheel, track-node and suspension
animators, spline tracks, and the definition reader). Every other
`LodSettings` and every other attribute is passed through, and no other
module is touched.

The simple tracks are deliberately left alone: the game builds them with an
infinite distance so a vehicle always has tracks. 1.0.0 and 1.0.1 forced
those too, which made the tracks of other tanks disappear in sniper mode.

Both are needed. The player's own vehicle has its LOD computed as top
priority, so the distance alone stops its animation. Every other vehicle goes
through the engine's priority budget, and with the default cap (none) it kept
animating however small the distance was. That was the bug in 1.0.0: your
own tank was fixed, the tanks around you were not.

The underlying fault is in how D3DMetal draws the animated chassis, and is
not fixed here. If a later D3DMetal or game release fixes it, remove the mod
to get the wheel and suspension animation back.
