Unicode True
RequestExecutionLevel user
Icon "stage/LanQiao.ico"
UninstallIcon "stage/LanQiao.ico"
VIProductVersion "2026.12.22.20"
VIAddVersionKey "ProductName" "蓝桥"
VIAddVersionKey "FileDescription" "蓝桥 Windows 安装程序"
VIAddVersionKey "FileVersion" "20261110.20"
VIAddVersionKey "LegalCopyright" "Based on Jami • GPL-3.0-or-later"
Name "蓝桥 20261110.20 (x64)"
OutFile "LanQiao-20261110.20-Windows-x64-Setup.exe"
InstallDir "$LOCALAPPDATA\Programs\Jami-Local-20261110"
SetCompressor /SOLID lzma
SetCompressorDictSize 32
ShowInstDetails show
ShowUninstDetails show
Page license
LicenseData "stage/COPYING"
Page instfiles
UninstPage uninstConfirm
UninstPage instfiles
!if /FileExists "stage/share/jami/cacert.pem"
!else
  !error "Run manifest.py to stage the Windows CA bundle before packaging"
!endif
Section
  SetShellVarContext current
  SetOutPath "$INSTDIR"
  File /r "slim-stage/*"
  !include "upgrade.nsh"
  IfFileExists "$INSTDIR\LanQiao.exe" 0 +3
  Delete "$INSTDIR\Jami.exe"
  Delete "$INSTDIR\jami.ico"
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  CreateShortcut "$SMPROGRAMS\蓝桥.lnk" "$INSTDIR\LanQiao.exe" "" "$INSTDIR\LanQiao.ico"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\JamiLocal20261110" "DisplayName" "蓝桥 20261110.20 (x64)"
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\JamiLocal20261110" "UninstallString" '"$INSTDIR\Uninstall.exe"'
  WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\JamiLocal20261110" "DisplayIcon" "$INSTDIR\LanQiao.exe"
SectionEnd
Section "Uninstall"
  SetShellVarContext current
  Delete "$SMPROGRAMS\蓝桥.lnk"
  !include "uninstall-files.nsh"
  Delete "$INSTDIR\Uninstall.exe"
  RMDir "$INSTDIR"
  DeleteRegKey HKCU "Software\Microsoft\Windows\CurrentVersion\Uninstall\JamiLocal20261110"
SectionEnd
