import plistlib,sys,tempfile,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import install_media_pg_macos as e
import install_wex087 as w
import windows_prepare_tahoe as win
import build_windows_quickstart_kit as kit

class MediaPGTests(unittest.TestCase):
    def config(self):
        return {"Kernel":{"Add":[{"Enabled":True,"BundlePath":"Lilu.kext"},
            {"Enabled":True,"BundlePath":w.KNOWN[0],"ExecutablePath":w.BIN,"PlistPath":w.INFO}]},
            "NVRAM":{"Add":{w.GUID:{"boot-args":"-allow3d -disablegfxfirmware"}},
                     "Delete":{w.GUID:["boot-args"]}}}
    def test_payload(self):
        b,i=e.payload(ROOT/"packages"/e.ARCHIVE)
        self.assertEqual(e.sha(b),e.BIN_SHA)
        self.assertEqual(e.sha(i),w.INFO_SHA)
        self.assertEqual((win.MEDIA_PG_FILENAME,win.MEDIA_PG_SHA),(e.ARCHIVE,e.ARCHIVE_SHA))
        self.assertIn("packages/"+e.ARCHIVE,kit.FILES)
        self.assertIn("scripts/install_media_pg_macos.py",kit.FILES)
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/e.ARCHIVE;f.write_bytes(b"bad")
            with self.assertRaises(RuntimeError):e.payload(f)
    def test_only_selected_entry_and_flag(self):
        c=self.config();raw=plistlib.dumps(c);new=plistlib.loads(e.candidate(raw))
        self.assertEqual(new["Kernel"]["Add"][1]["BundlePath"],e.TARGET)
        self.assertEqual(new["NVRAM"]["Add"][w.GUID]["boot-args"],"-allow3d -disablegfxfirmware "+e.FLAG)
        new["Kernel"]["Add"][1]=c["Kernel"]["Add"][1]
        new["NVRAM"]["Add"][w.GUID]["boot-args"]=c["NVRAM"]["Add"][w.GUID]["boot-args"]
        self.assertEqual(new,c)
    def test_reject_other_experiments(self):
        for flag in (e.FLAG,"-wex-sl4-mn432","-wex-sl4-present-sample","wex-fc-asfu-fps=0"):
            c=self.config();c["NVRAM"]["Add"][w.GUID]["boot-args"]+=" "+flag
            with self.assertRaises(RuntimeError):e.candidate(plistlib.dumps(c))
    def test_menu(self):
        s=(ROOT/"scripts/QuickStart-Mac.command").read_text()
        self.assertIn("18) media_pg_profile apply",s);self.assertIn("19) media_pg_profile rollback",s)

if __name__=="__main__":unittest.main()
