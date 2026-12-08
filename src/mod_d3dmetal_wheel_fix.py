# -*- coding: utf-8 -*-
"""D3DMetal wheel fix for World of Tanks.

Under Apple's D3DMetal (Game Porting Toolkit, CrossOver) with Improved
graphics, the animated chassis of nearby vehicles is drawn wrongly: the road
wheels leave the suspension and orbit one point near the drive sprocket. The
same vehicles are drawn correctly once they are far enough away that the
engine stops animating the chassis.

This mod makes that state permanent. The vehicle assembler builds the
animators' distance limits with shared_components.LodSettings(distance,
priority); here the distance it passes is replaced with a near-zero value, so
the chassis is never animated. Wheels no longer spin and the suspension no
longer flexes, on every vehicle.

Python 2.7 (the game client's interpreter).
"""

FORCED_LOD_DISTANCE = 0.01
_LOG_PREFIX = '[d3dmetal_wheel_fix]'


def _forcedLodSettings(original):
    def LodSettings(*args, **kwargs):
        if args:
            args = (FORCED_LOD_DISTANCE,) + tuple(args[1:])
        else:
            for key in list(kwargs):
                if 'ist' in key:
                    kwargs[key] = FORCED_LOD_DISTANCE
        return original(*args, **kwargs)

    return LodSettings


class _SharedComponentsProxy(object):
    """Stands in for the shared_components module inside model_assembler only,
    so no other user of LodSettings is affected."""

    def __init__(self, module):
        object.__setattr__(self, '_module', module)
        object.__setattr__(self, 'LodSettings', _forcedLodSettings(module.LodSettings))

    def __getattr__(self, name):
        return getattr(object.__getattribute__(self, '_module'), name)


def _install():
    from vehicle_systems import model_assembler
    module = getattr(model_assembler, 'shared_components', None)
    if module is None or not hasattr(module, 'LodSettings'):
        print '%s NOT active: model_assembler.shared_components.LodSettings not found ' \
              '(the game client changed; the mod needs an update)' % _LOG_PREFIX
        return
    if isinstance(module, _SharedComponentsProxy):
        return
    model_assembler.shared_components = _SharedComponentsProxy(module)
    print '%s active: chassis animation disabled at every distance' % _LOG_PREFIX


try:
    _install()
except Exception:
    import traceback
    print '%s NOT active: failed to install' % _LOG_PREFIX
    traceback.print_exc()
