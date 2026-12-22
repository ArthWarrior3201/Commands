[Setup]
AppId=ArthWarrior3201.Commands
AppName=Commands
AppVersion=1.1.0
DefaultDirName={localappdata}\Programs\Commands
DefaultGroupName=Commands
PrivilegesRequired=lowest
OutputDir=..\dist
OutputBaseFilename=Commands-Setup
Compression=lzma2
SolidCompression=yes
UninstallDisplayName=Commands

[Files]
Source: "..\dist\commands.bat"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\Commands"; Filename: "{cmd}"; Parameters: "/k ""{app}\commands.bat"""; WorkingDir: "{userdocs}"
Name: "{autodesktop}\Commands"; Filename: "{cmd}"; Parameters: "/k ""{app}\commands.bat"""; WorkingDir: "{userdocs}"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; Flags: unchecked

[Run]
Filename: "{cmd}"; Parameters: "/k ""{app}\commands.bat"""; WorkingDir: "{userdocs}"; Description: "Open Commands"; Flags: postinstall nowait skipifsilent
