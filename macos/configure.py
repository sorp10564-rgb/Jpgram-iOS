"""Configure the pinned native macOS checkout for the independent jpgram service."""
from pathlib import Path
import json
import os
import plistlib
import re

def change(file, start, replacement, end=None):
    f = Path(file)
    s = f.read_text(encoding="utf-8")
    a = s.index(start)
    b = s.index(end, a) if end else a + len(start)
    f.write_text(s[:a] + replacement + s[b:], encoding="utf-8")

net = "submodules/telegram-ios/submodules/TelegramCore/Sources/Network/Network.swift"
change(net, "let seedAddressList:", '''let jpAddresses = [UInt16(443), UInt16(2398)].flatMap { port in
                [false, true].map { media in
                    MTDatacenterAddress(ip: "177.3.216.87", port: port, preferForMedia: media, restrictToTcp: true, cdn: false, preferForProxy: false, secret: nil)
                }
            }
            for id in 1...5 {
                context.setSeedAddressSetForDatacenterWithId(id, seedAddressSet: MTDatacenterAddressSet(addressList: jpAddresses))
            }
            context.keychain = keychain
            // Replace stale cached routes on upgrade, including the download DCs.
            for id in 1...5 {
                context.updateAddressSetForDatacenter(withId: id, addressSet: MTDatacenterAddressSet(addressList: jpAddresses), forceUpdateSchemes: true)
            }
            if !supplementary {
                ''', "let externalRequestVerificationStream = arguments.")
change(net, "var rustDisabledReason = networkEngineRustDisabledReason(", 'var rustDisabledReason: String? = "jpgram uses MTProtoKit"\n            ', "#if os(macOS)")
auth = "submodules/telegram-ios/submodules/MtProtoKit/Sources/MTDatacenterAuthMessageService.m"
pem = """-----BEGIN RSA PUBLIC KEY-----
MIIBCgKCAQEAw2CeEYZNwFnGK4nTAfWPVHyrIdmRSfnQ1UV7Ylr5YoL/buoYGZgK
lCuui4jf8X3b5BySt6LQrwHe7Ttm/Dh7bc+VJ2DuRq32sbDJ1EeLK3SQpwRFK5tO
ncAoUS7lIFCmbXkL3IOrGzVFkI/RAZ8dvFZ6nwz8efEM49O05lPmII2GOUod3XVF
pf8SWo4j2PjSBFdYRi7MvJ95eeVQyLkX22c6VnFTXUl+zH23VAWeI7Xj0ESvmhOV
8uTGLdDyc4msCpgcsFZtaNOWFzsjbsb+PVWVxYck5+x5fdaloSzsjD7kMpVP3VVs
8lwofGtaFoVC2pIQAlW9yBAFGafMFNo/6QIDAQAB
-----END RSA PUBLIC KEY-----"""
assert pem.startswith("-----BEGIN RSA PUBLIC KEY-----")
change(auth, "testingPublicKeys = @[", "testingPublicKeys = @[[[MTDatacenterAuthPublicKey alloc] initWithPublicKey:@" + json.dumps(pem) + "]];\n        productionPublicKeys = testingPublicKeys;\n    ", "});")

api_id, api_hash = os.environ["APP_ID"], os.environ["APP_HASH"]
if not re.fullmatch(r"[1-9][0-9]{0,9}", api_id) or not re.fullmatch(r"[a-fA-F0-9]{32}", api_hash):
    raise SystemExit("Missing jpgram credentials")

config = Path("packages/ApiCredentials/Sources/ApiCredentials/Config.swift")
bundle = "gd.work.jpgr.mac"
for file in (config, Path("Telegram.xcodeproj/project.pbxproj")):
    source = file.read_text()
    assert "ru.keepcoder.Telegram" in source
    file.write_text(source.replace("ru.keepcoder.Telegram", bundle).replace("6N38VWS5BX", "JPGRAMMAC1"))

change(config, "public static var apiId:", f"""public static var apiId: Int32 {{ {api_id} }}
    public static var apiHash: String {{ "{api_hash}" }}
    """, "public static var bundleId:")
# An ad-hoc app cannot rely on a provisioned application group.
change(config, "public static var containerURL:", """public static var containerURL: URL? {
        let fm = FileManager.default
        guard let base = fm.urls(for: .applicationSupportDirectory, in: .userDomainMask).first else { return nil }
        let url = base.appendingPathComponent(bundleId).appendingPathComponent(prefix)
        do {
            try fm.createDirectory(at: url, withIntermediateDirectories: true)
            return url
        } catch { return nil }
    }
    public static func migrate() {}
    public static var legacyContainerURL: URL? { nil }
    """, "public static var group:")
app = Path("Telegram-Mac")
for file in app.glob("*.xcconfig"):
    file.write_text(re.sub(r"(?m)^(SFEED_URL|DSA_PEM_FILE|APPCENTER_SECRET)\s*=.*$", r"\1 =", file.read_text()))
info = app / "Info.plist"
plist = plistlib.loads(info.read_bytes())
plist.update(CFBundleName="jpgram", CFBundleDisplayName="jpgram",
             CFBundleURLTypes=[dict(CFBundleURLName=bundle, CFBundleURLSchemes=["jpgram"])])
for name in ("SUFeedURL", "SUPublicDSAKeyFile", "SUPublicEDKey", "AppCenterSecret"):
    plist.pop(name, None)
plist["SUEnableAutomaticChecks"] = False
info.write_bytes(plistlib.dumps(plist))
