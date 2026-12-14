#!/usr/bin/env python3
"""Apply LINKRO branding + built-in server settings to the source tree.

Run from anywhere: python3 linkro/apply_branding.py [--quick-support]
It edits files in place (including the libs/hbb_common submodule), so run it
on a fresh checkout, e.g. in CI right before the build. Every replacement must
match, otherwise the script fails loudly (an upstream change moved something).
"""
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
B = json.loads((ROOT / "linkro" / "branding.json").read_text(encoding="utf-8"))
ASSETS = ROOT / "linkro" / "assets"


def rs_str(s):
    return json.dumps(s, ensure_ascii=False)


def dart_str(s):
    # single-quoted Dart string literal; escape \, ', $ and newlines
    s = s.replace("\\", "\\\\").replace("'", "\\'").replace("$", "\\$").replace("\n", "\\n")
    return f"'{s}'"


def rc_str(s):
    return s.replace('"', '""')


def patch(rel, pairs):
    p = ROOT / rel
    text = p.read_text(encoding="utf-8")
    for old, new in pairs:
        n = text.count(old)
        if n == 0:
            sys.exit(f"[branding] '{old[:60]}' not found in {rel}")
        text = text.replace(old, new)
    p.write_text(text, encoding="utf-8")
    print(f"[branding] patched {rel} ({len(pairs)} replacements)")


def main():
    app = B["app_name"]
    if not app.isascii() or " " in app:
        sys.exit("app_name must be ASCII without spaces (used for paths/services)")

    # 1. Built-in ID server, key, app name (hbb_common submodule)
    patch(
        "libs/hbb_common/src/config.rs",
        [
            ('APP_NAME: RwLock<String> = RwLock::new("RustDesk".to_owned());',
             f"APP_NAME: RwLock<String> = RwLock::new({rs_str(app)}.to_owned());"),
            ('pub const RENDEZVOUS_SERVERS: &[&str] = &["rs-ny.rustdesk.com"];',
             f"pub const RENDEZVOUS_SERVERS: &[&str] = &[{rs_str(B['rendezvous_server'])}];"),
            ('pub const RS_PUB_KEY: &str = "OeVuKk5nlHiXp+APNn0Y3pC1Iwpwn44JGqrQCsWqmBw=";',
             f"pub const RS_PUB_KEY: &str = {rs_str(B['public_key'])};"),
        ],
    )
    if B.get("relay_server"):
        # Pre-fill the relay option as a built-in default (user can't be left on the public relay).
        patch(
            "libs/hbb_common/src/config.rs",
            [('pub static ref DEFAULT_SETTINGS: RwLock<HashMap<String, String>> = Default::default();',
              'pub static ref DEFAULT_SETTINGS: RwLock<HashMap<String, String>> = RwLock::new(['
              f'("relay-server".to_owned(), {rs_str(B["relay_server"])}.to_owned())'
              '].into_iter().collect());')],
        )

    # 2. Windows exe metadata
    patch(
        "Cargo.toml",
        [
            ('LegalCopyright = "Copyright © 2026 Purslane Tech Pte. Ltd. All rights reserved."',
             f"LegalCopyright = {rs_str(B['copyright'])}"),
            ('ProductName = "RustDesk"', f"ProductName = {rs_str(B['product_display_name'])}"),
            ('FileDescription = "RustDesk Remote Desktop"', f"FileDescription = {rs_str(B['file_description'])}"),
        ],
    )
    patch(
        "libs/portable/Cargo.toml",
        [
            ('description = "RustDesk Remote Desktop"', f"description = {rs_str(B['file_description'])}"),
            ('LegalCopyright = "Copyright © 2026 Purslane Tech Pte. Ltd. All rights reserved."',
             f"LegalCopyright = {rs_str(B['copyright'])}"),
            ('ProductName = "RustDesk"', f"ProductName = {rs_str(B['product_display_name'])}"),
            ('OriginalFilename = "rustdesk.exe"', f"OriginalFilename = {rs_str(app + '.exe')}"),
            ('FileDescription = "RustDesk Remote Desktop"', f"FileDescription = {rs_str(B['file_description'])}"),
        ],
    )
    patch(
        "flutter/windows/runner/Runner.rc",
        [
            ('VALUE "CompanyName", "Purslane Tech Pte. Ltd."', f'VALUE "CompanyName", "{rc_str(B["company"])}"'),
            ('VALUE "FileDescription", "RustDesk Remote Desktop"', f'VALUE "FileDescription", "{rc_str(B["file_description"])}"'),
            ('VALUE "LegalCopyright", "Copyright © 2026 Purslane Tech Pte. Ltd. All rights reserved."',
             f'VALUE "LegalCopyright", "{rc_str(B["copyright"])}"'),
            ('VALUE "ProductName", "RustDesk"', f'VALUE "ProductName", "{rc_str(B["product_display_name"])}"'),
        ],
    )
    patch("flutter/windows/runner/main.cpp",
          [('std::wstring app_name = L"RustDesk";', f'std::wstring app_name = L"{app}";')])

    # 3. Links and About text in the Flutter UI
    patch(
        "flutter/lib/desktop/pages/desktop_setting_page.dart",
        [
            ("launchUrlString('https://rustdesk.com/privacy.html');",
             f"launchUrlString({dart_str(B['privacy_url'])});"),
            ("launchUrlString('https://rustdesk.com');", f"launchUrlString({dart_str(B['website_url'])});"),
            ("'Copyright © ${DateTime.now().toString().substring(0, 4)} Purslane Tech Pte. Ltd.\\n$license',",
             f"{dart_str(B['about_text'] + chr(10))} + license,"),
        ],
    )
    patch("flutter/lib/desktop/pages/install_page.dart",
          [("'https://rustdesk.com/privacy.html'", dart_str(B["privacy_url"]))])
    patch("flutter/lib/desktop/pages/connection_page.dart",
          [('const url = "https://rustdesk.com/pricing";', f"const url = {dart_str(B['website_url'])};")])

    if "--quick-support" in sys.argv[1:]:
        # Customer-side build: only accepts incoming sessions, shows ID + password, no address book.
        patch(
            "libs/hbb_common/src/config.rs",
            [('pub static ref HARD_SETTINGS: RwLock<HashMap<String, String>> = Default::default();',
              'pub static ref HARD_SETTINGS: RwLock<HashMap<String, String>> = RwLock::new(vec!['
              '("conn-type".to_owned(), "incoming".to_owned())'
              '].into_iter().collect());')],
        )

    if B.get("hide_powered_by", True):
        patch("flutter/lib/common.dart",
              [('if (bind.mainGetBuildinOption(key: "hide-powered-by-me") == \'Y\') {',
                "if (true) {")])

    # 4. Icons and logos
    copies = {
        "icon.ico": ["res/icon.ico", "flutter/windows/runner/resources/app_icon.ico",
                     "flutter/assets/icon.ico"],
        "tray-icon.ico": ["res/tray-icon.ico"],
        "icon.png": ["res/icon.png", "flutter/assets/icon.png"],
        "icon.svg": ["flutter/assets/icon.svg"],
        "32x32.png": ["res/32x32.png"],
        "64x64.png": ["res/64x64.png"],
        "128x128.png": ["res/128x128.png"],
        "128x128@2x.png": ["res/128x128@2x.png"],
        "logo.png": ["flutter/assets/logo.png"],
        "logo_light.png": ["flutter/assets/logo_light.png"],
        "logo_dark.png": ["flutter/assets/logo_dark.png"],
    }
    for src, dsts in copies.items():
        for d in dsts:
            shutil.copyfile(ASSETS / src, ROOT / d)
    print("[branding] icons copied")
    print(f"[branding] done: app={app} server={B['rendezvous_server']}")


if __name__ == "__main__":
    main()
