#define MyAppName "Select & Translate"
#define MyAppVersion "1.1.0"
#define MyAppPublisher "SelectTranslate"
#define MyAppExeName "SelectTranslate.exe"

[Setup]
AppId={{A91F3C7B-2B47-4E37-9C2A-6D5B9F18A110}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\Select & Translate
DefaultGroupName={#MyAppName}
OutputDir=dist
OutputBaseFilename=SelectTranslate-Setup-1.1.0
Compression=lzma
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=lowest
UninstallDisplayIcon={app}\{#MyAppExeName}

[Files]
Source: "dist\SelectTranslate.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\Select & Translate"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\Select & Translate"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "إنشاء اختصار على سطح المكتب"; GroupDescription: "اختصارات إضافية:"

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "تشغيل Select & Translate"; Flags: nowait postinstall skipifsilent