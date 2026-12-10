# -*- coding: utf-8 -*-
"""D3DMetal wheel fix for World of Tanks.

Under Apple's D3DMetal (Game Porting Toolkit, CrossOver) with Improved
graphics, the animated chassis of nearby vehicles is drawn wrongly: the road
wheels leave the suspension and orbit one point near the drive sprocket. The
same vehicles are drawn correctly once they are far enough away that the
engine stops animating the chassis.

This mod makes that state permanent. The chassis animators get their limits
from shared_components.LodSettings(maxLodDistance, maxPriority), built in
model_assembler and, for vehicles whose definition carries its own chassis
lodSettings (mostly wheeled and siege-mode vehicles), in shared_readers. Both
places get a LodSettings that, when called from one of the chassis builders
listed in _CHASSIS_BUILDERS, substitutes a near-zero distance and a priority
cap of 0.

The distance alone is enough for the player's own vehicle, whose LOD is
computed as top priority. Every other vehicle goes through the engine's
priority budget, and with the default cap (None, no cap) it stayed animated
however small the distance; the cap of 0 takes them out of it as well.

Wheels no longer spin and the suspension no longer flexes, on every vehicle.

Python 2.7 (the game client's interpreter).
"""

import sys

FORCED_LOD_DISTANCE = 0.01
FORCED_MAX_PRIORITY = 0
_LOG_PREFIX = '[d3dmetal_wheel_fix]'

# The functions whose LodSettings drive the animated chassis. Every other
# LodSettings built in those modules is left alone: in particular the simple
# tracks, built with an infinite distance so that a vehicle always has
# tracks (forcing those hid the tracks in sniper mode in 1.0.0 and 1.0.1),
# and the traces, sensors and collision collector.
_CHASSIS_BUILDERS = frozenset((
    # vehicle_systems.model_assembler
    'createGeneralWheelsAnimator',
    'createTankWheelsAnimator',
    'createTrackNodesAnimator',
    'assembleSuspensionIfNeed',
    'assembleSplineTracks',
    # items.readers.shared_readers: groundNodes and leveredSuspension lodSettings
    'readLodSettings',
))


def _forcedLodSettings(original):
    def LodSettings(*args, **kwargs):
        if sys._getframe(1).f_code.co_name not in _CHASSIS_BUILDERS:
            return original(*args, **kwargs)
        kwargs.pop('maxLodDistance', None)
        kwargs.pop('maxPriority', None)
        args = (FORCED_LOD_DISTANCE, FORCED_MAX_PRIORITY) + tuple(args[2:])
        return original(*args, **kwargs)

    return LodSettings


class _SharedComponentsProxy(object):
    """Stands in for the shared_components module inside the chassis LOD
    builders only, so no other user of the module is affected."""

    def __init__(self, module):
        object.__setattr__(self, '_module', module)
        object.__setattr__(self, 'LodSettings', _forcedLodSettings(module.LodSettings))

    def __getattr__(self, name):
        return getattr(object.__getattribute__(self, '_module'), name)


def _proxyIn(module):
    """Swaps the proxy into module.shared_components. Returns False if the
    module does not look as expected."""
    current = getattr(module, 'shared_components', None)
    if isinstance(current, _SharedComponentsProxy):
        return True
    if current is None or not hasattr(current, 'LodSettings'):
        return False
    module.shared_components = _SharedComponentsProxy(current)
    return True


def _install():
    from vehicle_systems import model_assembler
    if not _proxyIn(model_assembler):
        print '%s NOT active: model_assembler.shared_components.LodSettings not found ' \
              '(the game client changed; the mod needs an update)' % _LOG_PREFIX
        return
    print '%s active: chassis animation disabled at every distance' % _LOG_PREFIX
    # Chassis lodSettings written in a vehicle's own definition (groundNodes,
    # leveredSuspension). Vehicle definitions are read on first use, after
    # mods load, so they pick this up.
    try:
        from items.readers import shared_readers
        if not _proxyIn(shared_readers):
            print '%s warning: shared_readers.shared_components.LodSettings not found; ' \
                  'vehicles with their own chassis lodSettings stay animated' % _LOG_PREFIX
    except Exception:
        import traceback
        print '%s warning: could not patch shared_readers' % _LOG_PREFIX
        traceback.print_exc()


try:
    _install()
except Exception:
    import traceback
    print '%s NOT active: failed to install' % _LOG_PREFIX
    traceback.print_exc()
