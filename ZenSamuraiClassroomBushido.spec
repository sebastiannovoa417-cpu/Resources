# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['pygame_fighting_game.py'],
    pathex=[],
    binaries=[],
    datas=[('assets', 'assets'), ('fonts', 'fonts'), ('master_controller_config.json', '.')],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='ZenSamuraiClassroomBushido',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['/Users/Sebastian/Downloads/LeadGenArchitect/SebastianAI.app/Contents/Resources/assets/app_icon.icns'],
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='ZenSamuraiClassroomBushido',
)
app = BUNDLE(
    coll,
    name='ZenSamuraiClassroomBushido.app',
    icon='/Users/Sebastian/Downloads/LeadGenArchitect/SebastianAI.app/Contents/Resources/assets/app_icon.icns',
    bundle_identifier='com.zensamurai.classroombushido',
    info_plist={
        'NSHighResolutionCapable': 'True',
        'CFBundleName': 'Zen Samurai: Classroom Bushido',
        'CFBundleDisplayName': 'Zen Samurai',
        'CFBundleVersion': '2.0.0',
        'CFBundleShortVersionString': '2.0.0',
        'NSHumanReadableCopyright': '© 2026 Zen Samurai Games',
    },
)
