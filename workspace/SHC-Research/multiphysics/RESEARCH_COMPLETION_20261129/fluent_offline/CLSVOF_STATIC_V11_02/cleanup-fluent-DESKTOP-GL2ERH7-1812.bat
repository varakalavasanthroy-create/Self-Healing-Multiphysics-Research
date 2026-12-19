echo off
set LOCALHOST=%COMPUTERNAME%
set KILL_CMD="C:\PROGRA~1\ANSYSI~1\v261\fluent/ntbin/win64/winkill.exe"

start "tell.exe" /B "C:\PROGRA~1\ANSYSI~1\v261\fluent\ntbin\win64\tell.exe" DESKTOP-GL2ERH7 64925 CLEANUP_EXITING
timeout /t 1
"C:\PROGRA~1\ANSYSI~1\v261\fluent\ntbin\win64\kill.exe" tell.exe
if /i "%LOCALHOST%"=="DESKTOP-GL2ERH7" (%KILL_CMD% 40408) 
if /i "%LOCALHOST%"=="DESKTOP-GL2ERH7" (%KILL_CMD% 32284) 
if /i "%LOCALHOST%"=="DESKTOP-GL2ERH7" (%KILL_CMD% 1812) 
if /i "%LOCALHOST%"=="DESKTOP-GL2ERH7" (%KILL_CMD% 41724)
del "C:\Users\Admin\Desktop\vasanth_25mem4r27\SHC-Research\multiphysics\RESEARCH_COMPLETION_20261129\fluent_offline\CLSVOF_STATIC_V11_02\cleanup-fluent-DESKTOP-GL2ERH7-1812.bat"
