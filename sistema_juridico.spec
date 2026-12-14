# sistema_juridico.spec
# -*- mode: python ; coding: utf-8 -*-

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[],  # No empaquetamos la BD ni datos/ dentro del EXE
    hiddenimports=[
        'tkinter',
        'tkinter.ttk',
        'tkinter.messagebox',
        'tkinter.filedialog',
        'sqlite3',
        'hashlib',
        'shutil',
        'datetime',
        'interfaz.dashboard',
        'interfaz.clientes',
        'interfaz.expedientes',
        'interfaz.seguimiento',
        'interfaz.agenda',
        'interfaz.finanzas',
        'interfaz.documentos',
        'interfaz.contratos',
        'interfaz.reportes',
        'interfaz.usuarios',
        'interfaz.despacho',
    ],
    hookspath=[],
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='SistemaJuridico',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,          # Sin ventana negra (modo ventana)
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,              # Si tienes un .ico, pon la ruta aquí: 'icono.ico'
)