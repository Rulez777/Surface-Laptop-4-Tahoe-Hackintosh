import sys,unittest,plistlib,tempfile,zipfile,json
from unittest import mock
from contextlib import contextmanager
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import install_wex086_power as p
import build_windows_quickstart_kit as kit
import windows_prepare_tahoe as win

class Wex086PowerTests(unittest.TestCase):
    def config(self):
        return {'Kernel':{'Add':[{'Enabled':True,'BundlePath':'Lilu.kext'},{'Enabled':True,'BundlePath':p.PRIOR,'ExecutablePath':p.BIN,'PlistPath':p.INFO}]},'NVRAM':{'Add':{p.GUID:{'boot-args':'-allow3d -disablegfxfirmware -wex-sl4-tgl-dmc -wex-sl4-heap-depth-trial -wex-tgl-gpurec -wex-sl4-rapl-cap'}},'Delete':{p.GUID:['boot-args']}},'PlatformInfo':{'Generic':{'SystemSerialNumber':'TEST-ONLY'}}}
    def test_bundle(self):
        b,i=p.read_bundle(ROOT/'packages'/p.ARCHIVE)
        self.assertEqual(p.sha(b),p.BIN_SHA)
        self.assertEqual(plistlib.loads(i)['CFBundleVersion'],'0.8.6')
        self.assertEqual(win.WEX086_SHA,p.ARCHIVE_SHA)
        self.assertIn('packages/'+p.ARCHIVE,kit.FILES)
        self.assertIn('scripts/install_wex086_power.py',kit.FILES)
    def test_profiles_switch_and_stock(self):
        original=self.config();raw=plistlib.dumps(original)
        for profile in ('pl15','pl30','stock','pl15'):
            raw=p.candidate(raw,profile);c=plistlib.loads(raw);e=p.selected(c)
            self.assertEqual(e['BundlePath'],p.TARGET)
            args=set(c['NVRAM']['Add'][p.GUID]['boot-args'].split())
            self.assertEqual(args & p.REMOVE,set(p.PROFILES[profile]))
            self.assertIn('-wex-sl4-heap-depth-trial',args)
            self.assertEqual(c['PlatformInfo'],original['PlatformInfo'])
    def test_refuse_duplicate_or_missing_baseline(self):
        c=self.config();c['Kernel']['Add'].append(dict(c['Kernel']['Add'][1]))
        with self.assertRaises(RuntimeError):p.candidate(plistlib.dumps(c),'pl30')
        c=self.config();c['NVRAM']['Add'][p.GUID]['boot-args']='-allow3d'
        with self.assertRaises(RuntimeError):p.candidate(plistlib.dumps(c),'pl15')
    def test_archive_rejects_corruption(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/p.ARCHIVE;f.write_bytes(b'bad')
            with self.assertRaises(RuntimeError):p.read_bundle(f)

    @unittest.skipUnless(sys.platform=='darwin','macOS helper import')
    def test_apply_switch_rollback_in_temporary_efi(self):
        import enable_xe_macos as base
        import install_reference_20261125 as ref
        with tempfile.TemporaryDirectory() as d:
            efi=Path(d)/'EFI';oc=efi/'OC';cfg=oc/'config.plist';win=efi/'Microsoft/Boot/bootmgfw.efi'
            old=oc/'Kexts'/p.PRIOR; (old/p.BIN).parent.mkdir(parents=True);(old/p.BIN).write_bytes(b'old-driver');(old/p.INFO).write_bytes(b'old-info')
            win.parent.mkdir(parents=True);win.write_bytes(b'windows-boot')
            original=plistlib.dumps(self.config());cfg.write_bytes(original)
            @contextmanager
            def mounted():yield efi
            def run(*args):
                return {'-buildVersion':'25G241','SPDisplaysDataType':'Metal Support: Metal 2','-lw0':'"revision-id" = <01000000>','ps':"Now drawing from 'AC Power'"}.get(args[-1],'')
            argv=['installer','apply','--profile','pl15','--bundle',str(ROOT/'packages'/p.ARCHIVE),'--ocvalidate','dummy']
            with mock.patch.object(base,'system_check'),mock.patch.object(base,'validate_config'),mock.patch.object(ref,'mounted',mounted),mock.patch.object(p,'run',run),mock.patch.object(p.os,'geteuid',return_value=0),mock.patch.object(p.os,'sync'),mock.patch.object(p,'OLD_SHA',{p.sha(b'old-driver')}),mock.patch.object(sys,'argv',argv):
                p.main();self.assertIn('-wex-sl4-pl15',plistlib.loads(cfg.read_bytes())['NVRAM']['Add'][p.GUID]['boot-args']);self.assertEqual((oc/'config-SL4-WEX086-original.plist').read_bytes(),original)
                argv[3]='pl30';p.main();a=plistlib.loads(cfg.read_bytes())['NVRAM']['Add'][p.GUID]['boot-args'];self.assertIn('-wex-sl4-pl30',a);self.assertNotIn('-wex-sl4-pl15',a)
                argv[3]='stock';p.main();a=plistlib.loads(cfg.read_bytes())['NVRAM']['Add'][p.GUID]['boot-args'];self.assertFalse(set(a.split()) & p.REMOVE)
                argv[1]='rollback';p.main()
                self.assertEqual(cfg.read_bytes(),original);self.assertEqual(win.read_bytes(),b'windows-boot');self.assertEqual((old/p.BIN).read_bytes(),b'old-driver');self.assertFalse((oc/'SL4-WEX086-state.json').exists())
