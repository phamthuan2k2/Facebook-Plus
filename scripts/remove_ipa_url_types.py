#!/usr/bin/env python3
"""Remove URL registrations from the main app in a decrypted IPA."""
import plistlib
import sys
import zipfile
from pathlib import Path


def main(source, destination):
    with zipfile.ZipFile(source) as original, zipfile.ZipFile(destination, "w") as result:
        matches = [name for name in original.namelist()
                   if name.startswith("Payload/") and name.endswith(".app/Info.plist")
                   and name.count("/") == 2]
        if len(matches) != 1:
            raise ValueError("Expected exactly one main app Info.plist")
        for entry in original.infolist():
            data = original.read(entry)
            if entry.filename == matches[0]:
                info = plistlib.loads(data)
                info.pop("CFBundleURLTypes", None)
                data = plistlib.dumps(info, fmt=plistlib.FMT_BINARY)
            result.writestr(entry, data)


if __name__ == "__main__":
    if len(sys.argv) != 3 or Path(sys.argv[1]).resolve() == Path(sys.argv[2]).resolve():
        raise SystemExit("Usage: remove_ipa_url_types.py INPUT.ipa OUTPUT.ipa")
    main(sys.argv[1], sys.argv[2])
