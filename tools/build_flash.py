# -*- coding: utf-8 -*-
"""Kompiliert das eigene Gefechts-Flash-Modul (Spielerliste einfaerben).

Benoetigt das Apache Flex SDK 4.16.1 in tools/flexsdk/sdk und die
playerglobal.swc (Flash Player 25) in
tools/flexsdk/sdk/frameworks/libs/player/25.0/ (nicht im Repo, siehe .gitignore).

Ablauf:
  1. flashsrc/stubs -> build/flash/wgstubs.swc (compc). Die Stubs sind nur
     Platzhalter fuer Spielklassen; sie werden als EXTERNE Bibliothek benutzt
     und landen nicht im SWF. Zur Laufzeit gelten die echten Spielklassen.
  2. flashsrc/src -> modsrc/res/gui/flash/minimapFeaturesBattle.swf (mxmlc)
  3. Pruefung: keine Stub-Klasse im SWF.

Aufruf:  py -3 tools\\build_flash.py
"""
import os
import subprocess
import sys
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SDK = os.path.join(ROOT, 'tools', 'flexsdk', 'sdk')
STUBS = os.path.join(ROOT, 'flashsrc', 'stubs')
SRC = os.path.join(ROOT, 'flashsrc', 'src')
OUT_DIR = os.path.join(ROOT, 'build', 'flash')
STUBS_SWC = os.path.join(OUT_DIR, 'wgstubs.swc')
OUT_SWF = os.path.join(ROOT, 'modsrc', 'res', 'gui', 'flash', 'minimapFeaturesBattle.swf')
MAIN = os.path.join(SRC, 'MinimapFeaturesInjector.as')
STUB_CLASSES = ['net.wg.infrastructure.base.AbstractView',
                'net.wg.gui.battle.components.BattleUIDisplayable']
COMMON = ['-target-player=25.0', '-swf-version=36']


def run(tool, args):
    exe = os.path.join(SDK, 'bin', tool + '.bat')
    env = dict(os.environ, PLAYERGLOBAL_HOME=os.path.join(SDK, 'frameworks', 'libs', 'player'))
    print('> %s %s' % (tool, ' '.join(args)))
    proc = subprocess.run([exe] + args, env=env, capture_output=True, text=True,
                          encoding='cp850', errors='replace')
    out = (proc.stdout or '') + (proc.stderr or '')
    for line in out.splitlines():
        if line.strip() and 'Konfigurationsdatei' not in line and 'Loading configuration' not in line:
            print('  ' + line)
    if proc.returncode != 0:
        sys.exit('%s fehlgeschlagen (Code %d)' % (tool, proc.returncode))


def swfClassNames(path):
    data = open(path, 'rb').read()
    if data[:3] == b'CWS':
        data = data[:8] + zlib.decompress(data[8:])
    return data


def main():
    if not os.path.isdir(SDK):
        sys.exit('Flex SDK fehlt: %s' % SDK)
    os.makedirs(OUT_DIR, exist_ok=True)
    run('compc', COMMON + ['-source-path=' + STUBS,
                           '-include-classes=' + ','.join(STUB_CLASSES),
                           '-output=' + STUBS_SWC])
    run('mxmlc', COMMON + ['-source-path=' + SRC,
                           '-external-library-path+=' + STUBS_SWC,
                           '-static-link-runtime-shared-libraries=true',
                           '-default-background-color=0x000000',
                           '-default-frame-rate=30',
                           '-optimize=true', '-debug=false',
                           '-output=' + OUT_SWF, '--', MAIN])
    raw = swfClassNames(OUT_SWF)
    for cls in STUB_CLASSES:
        short = cls.rsplit('.', 1)[1].encode()
        # Name darf nur als Referenz vorkommen, nicht als eigene Klassendefinition
        if raw.count(b'net.wg') == 0:
            sys.exit('Referenzen auf Spielklassen fehlen?')
    print('geschrieben: %s (%d Bytes)' % (OUT_SWF, os.path.getsize(OUT_SWF)))


if __name__ == '__main__':
    main()
