from pathlib import Path
import hashlib
import shutil
stage=Path('stage')
assert (stage/'LanQiao.exe').is_file()
assert (stage/'LanQiao.ico').is_file()
assert (stage/'platforms/qwindows.dll').is_file()
assert (stage/'Qt6Core.dll').is_file()
assert (stage/'qml/QtQuick').is_dir()
# Only package the audited bundle tracked in the pinned client checkout.
ca = Path(__file__).resolve().parents[2] / 'client-qt/extras/packaging/windows-ca'
dest = stage / 'share/jami'
dest.mkdir(parents=True, exist_ok=True)
bundle = (ca / 'cacert.pem').read_bytes()
if hashlib.sha256(bundle).hexdigest() != 'e356a5219f234da64b8589947e3a6f1ed9fc0906358c8d354d804bf3c0ff2f12':
    raise ValueError('CA bundle checksum mismatch')
(dest / 'cacert.pem').write_bytes(bundle)
shutil.copyfile(ca / 'MPL-2.0.txt', dest / 'MPL-2.0.txt')
files=sorted(p for p in stage.rglob('*') if p.is_file())
dirs=sorted((p for p in stage.rglob('*') if p.is_dir()),key=lambda p:-len(p.parts))
def name(p):
    s=p.relative_to(stage).as_posix().replace('/','\\')
    assert not set('$"*:<>?\n\r') & set(s)
    return s
with open('uninstall-files.nsh','w',encoding='utf8') as out:
    for f in files:
        assert f.suffix.lower() not in ('.pdb','.pfx','.key','.ini','.p12','.jks')
        print('Delete "$INSTDIR\\'+name(f)+'"',file=out)
    for d in dirs:print('RMDir "$INSTDIR\\'+name(d)+'"',file=out)
Path('windows-files.sha256').write_text(''.join(hashlib.file_digest(f.open('rb'),'sha256').hexdigest()+'  '+f.relative_to(stage).as_posix()+'\n' for f in files),encoding='utf8')
print('Checked files:',len(files))
