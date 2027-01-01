[Setup]
AppId={{9F4B3C21-7D2A-4B5E-9A11-KAWAIICODE01}
AppName=KawaiiCode
AppVersion=1.0.0
AppPublisher=KawaiiCode
DefaultDirName={localappdata}\Programs\KawaiiCode
DefaultGroupName=KawaiiCode
AllowNoIcons=yes
PrivilegesRequired=lowest
OutputDir=dist
OutputBaseFilename=KawaiiCode-Setup
SetupIconFile=assets\app_icon.ico
Compression=lzma2
SolidCompression=yes
WizardStyle=modern

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
Source: "dist\KawaiiCode\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\KawaiiCode"; Filename: "{app}\KawaiiCode.exe"
Name: "{group}\Uninstall KawaiiCode"; Filename: "{uninstallexe}"
Name: "{autodesktop}\KawaiiCode"; Filename: "{app}\KawaiiCode.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\KawaiiCode.exe"; Description: "{cm:LaunchProgram,KawaiiCode}"; Flags: nowait postinstall skipifsilent
