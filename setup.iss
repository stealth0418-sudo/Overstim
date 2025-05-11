#define MyAppName "OverStim"
#define MyAppVersion GetEnv("VERSION")
#define MyAppExeName "OverStim.exe"
#define MyAppIcon "assets\icon.ico"

[Setup]
AppName="{#MyAppName}"
AppVersion="{#MyAppVersion}"
DefaultDirName="{autopf}\{#MyAppName}"
OutputDir="output"
OutputBaseFilename="{#MyAppName} {#MyAppVersion}"
PrivilegesRequired=lowest
DisableProgramGroupPage=yes
SetupIconFile="{#MyAppIcon}"

[Files]
Source: "dist\OverStim\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion
Source: "overstim\version.txt"; DestDir: "{app}\overstim"; Flags: ignoreversion
Source: "config.ini"; DestDir: "{app}"; Flags: onlyifdoesntexist
Source: "config_default.ini"; DestDir: "{app}"; Flags: ignoreversion

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"

[Icons]
Name: "{autoprograms}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; IconFilename:"{app}\{#MyAppIcon}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; IconFilename:"{app}\{#MyAppIcon}"; Tasks: desktopicon

; [InstallDelete]
; Type: filesandordirs; Name: "{app}\*"

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Run {#MyAppName}"; Flags: nowait postinstall skipifsilent
Filename: "{sys}\cmd.exe"; Parameters: "/c start """" ""https://codeberg.org/pharmercy/OverStim"""; Description: "Open the OverStim website with usage instructions, community links, and more"; Flags: nowait postinstall skipifsilent unchecked
