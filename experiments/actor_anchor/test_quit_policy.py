"""Compile the pinned frontend's real quit predicate; never launch a GUI.

The optional open-source cache is not a runtime dependency. Source ancestry and
GPL notices remain in snapshot_sources.json and the experiment README.
"""
import ctypes
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tempfile
import unittest
from quit_policy import SINGLE_PRESS_QUIT_SETTING

ROOT=Path(__file__).resolve().parents[2]
PIN=ROOT/'local/qualification/phase06-ra-source/RetroArch-69a4f0ea1e8aaf442ae4858f2e7f2b31a1776576'


@unittest.skipUnless((PIN/'runloop.c').is_file(), 'requires pinned open-source frontend cache')
class QuitPolicyTests(unittest.TestCase):
    def test_single_press_config_reaches_real_quit_predicate(self):
        source=(PIN/'runloop.c').read_text()
        defaults=(PIN/'config.def.h').read_text()
        identities=json.loads(Path(__file__).with_name('snapshot_sources.json').read_text())['diagnostic_quit_policy']['source_sha256']
        for name,digest in identities.items():
            self.assertEqual(hashlib.sha256((PIN/name).read_bytes()).hexdigest(),digest)
        default=re.search(r'#define DEFAULT_QUIT_PRESS_TWICE (true|false)',defaults).group(1)=='true'
        block=source.split('/* Check quit hotkey */',1)[1]
        condition=re.search(r'if\s*\(\s*trig_quit_key\s*&&\s*quit_press_twice\)',block).group()
        assignment=re.search(r'trig_quit_key\s*=\s*\(cur_time - quit_key_time < QUIT_DELAY_USEC\);',block).group()
        # This is the exact branch/assignment from pinned GPL source, compiled
        # only into a disposable local test translation unit.
        macro=re.search(r'^#define QUIT_DELAY_USEC[^\n]+',source,re.M).group()
        code='#include <stdbool.h>\n'+macro+'\n'+'''
bool accepted(bool quit_press_twice, long long quit_key_time, long long cur_time) {
 bool trig_quit_key=true;
 '''+condition+' { '+assignment+' } return trig_quit_key; }\n'
        configured=re.fullmatch(r'quit_press_twice = "(true|false)"\n',SINGLE_PRESS_QUIT_SETTING).group(1)=='true'
        self.assertTrue(default)
        with tempfile.TemporaryDirectory() as temp:
            c=Path(temp)/'policy.c';lib=Path(temp)/'policy.dylib';c.write_text(code)
            subprocess.run(['/usr/bin/cc','-std=c17','-Wall','-Wextra','-Werror','-dynamiclib',str(c),'-o',str(lib)],check=True,capture_output=True)
            f=ctypes.CDLL(str(lib)).accepted
            f.argtypes=[ctypes.c_bool,ctypes.c_longlong,ctypes.c_longlong];f.restype=ctypes.c_bool
            # First press after the double-press window is rejected by default.
            self.assertFalse(f(default,0,6000000))
            self.assertTrue(f(configured,0,6000000))
            # Preserve strict window boundary behavior of the original source.
            self.assertTrue(f(default,0,2999999))
            self.assertFalse(f(default,0,3000000))
