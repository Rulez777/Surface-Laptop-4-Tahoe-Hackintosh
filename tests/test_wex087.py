import plistlib
import sys
import tempfile
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import install_wex087 as w
import windows_prepare_tahoe as win
import build_windows_quickstart_kit as kit

class OfficialPairTests(unittest.TestCase):
    def config(self):
        return {'Kernel':{'Add':[{'Enabled':True,'BundlePath':'Lilu.kext'},
            {'Enabled':True,'BundlePath':w.KNOWN[0],'ExecutablePath':w.BIN,'PlistPath':w.INFO}]},
            'NVRAM':{'Add':{w.GUID:{'boot-args':'-allow3d -disablegfxfirmware'}}}}
    def test_selected(self):
        raw=plistlib.dumps(self.config())
        self.assertEqual(w.selected(raw),w.KNOWN[0])
        c=self.config(); c['Kernel']['Add'].append(c['Kernel']['Add'][-1].copy())
        with self.assertRaises(RuntimeError):w.selected(plistlib.dumps(c))
        c=self.config(); c['NVRAM']['Add'][w.GUID]['boot-args']+=' -wex-noaccel'
        with self.assertRaises(RuntimeError):w.selected(plistlib.dumps(c))
    def test_pins(self):
        self.assertEqual((win.WEX087_SHA,win.GRAPHICS046_SHA),(w.WEX_SHA,w.GRAPHICS_SHA))
        self.assertIn('scripts/install_wex087.py',kit.FILES)
        self.assertIn('docs/WHATEVERXE-087.md',kit.FILES)
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); (p/w.WEX).write_bytes(b'wrong'); (p/w.GRAPHICS).write_bytes(b'wrong')
            with self.assertRaises(RuntimeError):w.checked_pair(p)
    def test_tree_digest(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); self.assertIsNone(w.tree_digest(p/'absent'))
            (p/'file').write_bytes(b'a'); h=w.tree_digest(p)
            (p/'file').write_bytes(b'b'); self.assertNotEqual(w.tree_digest(p),h)
    def test_old_graphics_repair_guard(self):
        text=(ROOT/'scripts/QuickStart-Mac.command').read_text()
        self.assertIn('if ! graphics046_installed; then',text)
        self.assertIn('14) wex087_profile apply',text)

if __name__=='__main__':unittest.main()
