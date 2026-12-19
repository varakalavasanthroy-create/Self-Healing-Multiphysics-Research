echo off
set LOCALHOST=%COMPUTERNAME%
set KILL_CMD="C:\PROGRA~1\ANSYSI~1\v261\fluent/ntbin/win64/winkill.exe"

start "tell.exe" /B "C:\PROGRA~1\ANSYSI~1\v261\fluent\ntbin\win64\tell.exe" DESKTOP-GL2ERH7 63208 CLEANUP_EXITING
timeout /t 1
"C:\PROGRA~1\ANSYSI~1\v261\fluent\ntbin\win64\kill.exe" tell.exe
if /i "%LOCALHOST%"=="DESKTOP-GL2ERH7" (%KILL_CMD% 42988) 
if /i "%LOCALHOST%"=="DESKTOP-GL2ERH7" (%KILL_CMD% 18924) 
if /i "%LOCALHOST%"=="DESKTOP-GL2ERH7" (%KILL_CMD% 35876)
del "C:\Users\Admin\Desktop\vasanth_25mem4r27\SHC-Research\multiphysics\WORKBENCH_MULTIPHYSICS_CAMPAIGN_v02\FLUENT_A02_NATIVE_REOPEN\cleanup-fluent-DESKTOP-GL2ERH7-18924.bat"
