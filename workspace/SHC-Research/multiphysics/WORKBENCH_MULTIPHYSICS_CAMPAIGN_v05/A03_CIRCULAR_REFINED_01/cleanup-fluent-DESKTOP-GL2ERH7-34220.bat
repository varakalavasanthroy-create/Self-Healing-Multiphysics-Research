echo off
set LOCALHOST=%COMPUTERNAME%
set KILL_CMD="C:\PROGRA~1\ANSYSI~1\v261\fluent/ntbin/win64/winkill.exe"

start "tell.exe" /B "C:\PROGRA~1\ANSYSI~1\v261\fluent\ntbin\win64\tell.exe" DESKTOP-GL2ERH7 57460 CLEANUP_EXITING
timeout /t 1
"C:\PROGRA~1\ANSYSI~1\v261\fluent\ntbin\win64\kill.exe" tell.exe
if /i "%LOCALHOST%"=="DESKTOP-GL2ERH7" (%KILL_CMD% 36552) 
if /i "%LOCALHOST%"=="DESKTOP-GL2ERH7" (%KILL_CMD% 22688) 
if /i "%LOCALHOST%"=="DESKTOP-GL2ERH7" (%KILL_CMD% 34220) 
if /i "%LOCALHOST%"=="DESKTOP-GL2ERH7" (%KILL_CMD% 30472)
del "C:\Users\Admin\Desktop\vasanth_25mem4r27\SHC-Research\multiphysics\WORKBENCH_MULTIPHYSICS_CAMPAIGN_v05\A03_CIRCULAR_REFINED_01\cleanup-fluent-DESKTOP-GL2ERH7-34220.bat"
