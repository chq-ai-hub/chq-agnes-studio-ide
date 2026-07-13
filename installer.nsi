; CHQ Agnes Studio IDE Installer
; CHQ Technologies Inc. (c) 2026 Richard Chen Chenhongqiang

Name "CHQ Agnes Studio IDE"
OutFile "CHQ-Agnes-Studio-IDE-Setup.exe"
InstallDir "$PROGRAMFILES\CHQ Technologies\Agnes Studio IDE"
RequestExecutionLevel admin

Page directory
Page instfiles

Section ""
  SetOutPath $INSTDIR
  File "dist\CHQ-Agnes-Studio-IDE.exe"

  ; Start Menu shortcut
  CreateDirectory "$SMPROGRAMS\CHQ Technologies"
  CreateShortcut "$SMPROGRAMS\CHQ Technologies\CHQ Agnes Studio IDE.lnk" "$INSTDIR\CHQ-Agnes-Studio-IDE.exe"

  ; Desktop shortcut
  CreateShortcut "$DESKTOP\CHQ Agnes Studio IDE.lnk" "$INSTDIR\CHQ-Agnes-Studio-IDE.exe"

  ; Registry uninstall
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\CHQAgnesStudioIDE" "DisplayName" "CHQ Agnes Studio IDE"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\CHQAgnesStudioIDE" "Publisher" "CHQ Technologies Inc."
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\CHQAgnesStudioIDE" "DisplayVersion" "2.0.0"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\CHQAgnesStudioIDE" "UninstallString" "$INSTDIR\uninstall.exe"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\CHQAgnesStudioIDE" "InstallLocation" "$INSTDIR"

  ; Uninstaller
  WriteUninstaller "$INSTDIR\uninstall.exe"
SectionEnd

Section "Uninstall"
  Delete "$INSTDIR\CHQ-Agnes-Studio-IDE.exe"
  Delete "$INSTDIR\uninstall.exe"
  Delete "$SMPROGRAMS\CHQ Technologies\CHQ Agnes Studio IDE.lnk"
  Delete "$DESKTOP\CHQ Agnes Studio IDE.lnk"
  RMDir "$SMPROGRAMS\CHQ Technologies"
  RMDir "$INSTDIR"
  DeleteRegKey HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\CHQAgnesStudioIDE"
SectionEnd
