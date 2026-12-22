[Setup]
AppId=ArthWarrior3201.Commands
AppName=Commands
AppVersion=1.2.0
DefaultDirName={localappdata}\Programs\Commands
DefaultGroupName=Commands
PrivilegesRequired=lowest
OutputDir=..\dist
OutputBaseFilename=Commands-Setup
Compression=lzma2
SolidCompression=yes
UninstallDisplayName=Commands

[Files]
Source: "..\dist\Commands\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\Commands"; Filename: "{app}\Commands.exe"; WorkingDir: "{userdocs}"
Name: "{autodesktop}\Commands"; Filename: "{app}\Commands.exe"; WorkingDir: "{userdocs}"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; Flags: unchecked

[Run]
Filename: "{app}\Commands.exe"; WorkingDir: "{userdocs}"; Description: "Open Commands"; Flags: postinstall nowait skipifsilent
