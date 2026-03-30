# -*- mode: python ; coding: utf-8 -*-
import os

block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('../env/.env', 'env/.env'),
        ('../assets/images/nuevo_pedido.png', 'assets/images'),
        ('../assets/images/favicon.ico', 'assets/images'),
        ('C:/Users/jonat/AppData/Local/Programs/Python/Python313-32/Lib/site-packages/mysql/connector/locales', 'mysql/connector/locales'),
        ('C:/Users/jonat/AppData/Local/Programs/Python/Python313-32/Lib/site-packages/mysql/connector/authentication', 'mysql/connector/authentication')
    ],
    hiddenimports=[
        'mysql.connector',
        'mysql.connector.locales.eng.client_error',
        'mysql.connector.connection_cext',
        'mysql.connector.authentication',
        'mysql.connector.authentication.MySQLNativePasswordAuthPlugin',
        'reportlab',
        'dotenv',
        'PIL',
        'google.generativeai',
        'pywhatkit',
        'serial'
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='SistemaPedidos',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='../assets/images/favicon.ico'
)
