from pathlib import Path
import hashlib
stage=Path('stage')
assert (stage/'Jami.exe').is_file()
assert (stage/'platforms/qwindows.dll').is_file()
assert (stage/'Qt6Core.dll').is_file()
assert (stage/'qml/QtQuick').is_dir()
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
