import bpy, sys, importlib, pkgutil
bpy.ops.preferences.addon_enable(module='bl_ext.user_default.mpfb') if 'bl_ext.user_default.mpfb' not in bpy.context.preferences.addons else None
S = 'bl_ext.user_default.mpfb.services.'
for n in ('locationservice', 'humanservice', 'targetservice', 'assetservice', 'materialservice', 'rigservice', 'clothesservice', 'animationservice'):
    try: m = importlib.import_module(S+n)
    except Exception as e: print(n, 'ERRO', e); continue
    c = next(getattr(m, k) for k in dir(m) if k.lower() == n); print('==', n, [k for k in dir(c) if not k.startswith('_')])
from importlib import import_module
L = import_module(S+'locationservice').LocationService; print('user_data', L.get_user_data()); print('mpfb_data', L.get_mpfb_data())
print('ops', [o for o in dir(bpy.ops.mpfb)])
