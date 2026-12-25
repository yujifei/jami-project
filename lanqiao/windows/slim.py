from pathlib import Path
import re,shutil

def excluded(p):
    if p.endswith('.qmltypes') or p.startswith('qmltooling/'):
        return True
    if p.startswith(('translations/qt_', 'share/jami/translations/jami_client_qt_')) and p.endswith('.qm'):
        return not re.search(r'qt_(zh|en|cmn)(?:[_.-]|$)',p)
    styles=('Fusion', 'Imagine', 'Material', 'Windows', 'FluentWinUI3')
    return any(p.startswith('qml/QtQuick/Controls/'+style+'/') or
               p in ('Qt6QuickControls2'+style+'.dll','Qt6QuickControls2'+style+'StyleImpl.dll')
               for style in styles)

def make_slim(stage,dest,upgrade):
    assert (stage/'LanQiao.exe').is_file() and stage.resolve()!=dest.resolve()
    removed=[]
    dirs=set()
    for f in sorted(stage.rglob('*')):
        if not f.is_file():continue
        rel=f.relative_to(stage)
        if excluded(rel.as_posix()):
            removed.append((rel,f.stat().st_size))
            dirs.update(d for d in rel.parents if d.parts)
            continue
        out=dest/rel
        out.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(f,out)
    assert all((dest/f).exists() for f in ['Qt6QuickControls2Basic.dll','Qt6QuickControls2Universal.dll',
        'share/jami/translations/jami_client_qt_zh_CN.qm','translations/qt_zh_CN.qm','qml/QtQuick/Controls/Universal/qmldir'])
    # Only remove previously shipped, now redundant files on an in-place upgrade.
    def nsis(p):
        s=p.as_posix().replace('/','\\')
        if set('$"*:<>?\n\r') & set(s) or '..' in p.parts:raise ValueError(p)
        return '"$INSTDIR\\'+s+'"'
    with upgrade.open('w',encoding='utf8') as h:
        for rel,_ in removed:
            print('Delete '+nsis(rel),file=h)
        for directory in sorted(dirs,key=lambda d:(-len(d.parts),str(d))):
            if not (dest/directory).exists():
                print('RMDir '+nsis(directory),file=h)
    print('Excluded',len(removed),'files,',sum(size for p,size in removed),'bytes')

if __name__=='__main__':
    stage=Path('stage')
    dest=Path('slim-stage')
    if dest.exists():
        raise SystemExit('Use a clean packaging directory')
    make_slim(stage,dest,Path('upgrade.nsh'))
    with Path('uninstall-files.nsh').open('w',encoding='utf8') as out:
        entries=sorted(dest.rglob('*'))
        for f in entries:
            if f.is_file():
                assert f.suffix.lower() not in ('.pdb','.pfx','.key','.ini','.p12','.jks')
                print('Delete "$INSTDIR\\'+f.relative_to(dest).as_posix().replace('/','\\')+'"',file=out)
        for d in reversed(entries):
            if d.is_dir():
                print('RMDir "$INSTDIR\\'+d.relative_to(dest).as_posix().replace('/','\\')+'"',file=out)
