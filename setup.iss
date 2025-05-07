#define MyAppName "OverStim"
#define MyAppVersion "0.1.5"
#define MyAppExeName "OverStim.exe"
#define MyAppIcon "assets\icon.ico"

[Setup]
AppName="{#MyAppName}"
AppVersion="{#MyAppVersion}"
DefaultDirName="{autopf}\{#MyAppName}"
OutputDir="Output"
OutputBaseFilename="{#MyAppName} {#MyAppVersion}"
PrivilegesRequired=lowest
DisableProgramGroupPage=yes
SetupIconFile="{#MyAppIcon}"

[Files]
Source: "dist\OverStim\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"

[Icons]
Name: "{autoprograms}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; IconFilename:"{app}\{#MyAppIcon}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; IconFilename:"{app}\{#MyAppIcon}"; Tasks: desktopicon

[InstallDelete]
Type: filesandordirs; Name: "{app}\*"
