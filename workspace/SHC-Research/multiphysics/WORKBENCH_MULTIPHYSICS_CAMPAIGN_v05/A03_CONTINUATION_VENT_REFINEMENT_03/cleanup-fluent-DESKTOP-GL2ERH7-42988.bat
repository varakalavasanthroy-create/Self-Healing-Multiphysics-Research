echo off
set LOCALHOST=%COMPUTERNAME%
set KILL_CMD="C:\PROGRA~1\ANSYSI~1\v261\fluent/ntbin/win64/winkill.exe"

start "tell.exe" /B "C:\PROGRA~1\ANSYSI~1\v261\fluent\ntbin\win64\tell.exe" DESKTOP-GL2ERH7 63399 CLEANUP_EXITING
timeout /t 1
"C:\PROGRA~1\ANSYSI~1\v261\fluent\ntbin\win64\kill.exe" tell.exe
if /i "%LOCALHOST%"=="DESKTOP-GL2ERH7" (%KILL_CMD% 44764) 
if /i "%LOCALHOST%"=="DESKTOP-GL2ERH7" (%KILL_CMD% 16068) 
if /i "%LOCALHOST%"=="DESKTOP-GL2ERH7" (%KILL_CMD% 42988) 
if /i "%LOCALHOST%"=="DESKTOP-GL2ERH7" (%KILL_CMD% 44136)
del "C:\Users\Admin\Desktop\vasanth_25mem4r27\SHC-Research\multiphysics\WORKBENCH_MULTIPHYSICS_CAMPAIGN_v05\A03_CONTINUATION_VENT_REFINEMENT_03\cleanup-fluent-DESKTOP-GL2ERH7-42988.bat"
