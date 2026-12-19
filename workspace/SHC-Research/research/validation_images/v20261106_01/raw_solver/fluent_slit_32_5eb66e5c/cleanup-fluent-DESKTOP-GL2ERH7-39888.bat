echo off
set LOCALHOST=%COMPUTERNAME%
set KILL_CMD="C:\PROGRA~1\ANSYSI~1\v261\fluent/ntbin/win64/winkill.exe"

start "tell.exe" /B "C:\PROGRA~1\ANSYSI~1\v261\fluent\ntbin\win64\tell.exe" DESKTOP-GL2ERH7 56127 CLEANUP_EXITING
timeout /t 1
"C:\PROGRA~1\ANSYSI~1\v261\fluent\ntbin\win64\kill.exe" tell.exe
if /i "%LOCALHOST%"=="DESKTOP-GL2ERH7" (%KILL_CMD% 27212) 
if /i "%LOCALHOST%"=="DESKTOP-GL2ERH7" (%KILL_CMD% 25780) 
if /i "%LOCALHOST%"=="DESKTOP-GL2ERH7" (%KILL_CMD% 39888) 
if /i "%LOCALHOST%"=="DESKTOP-GL2ERH7" (%KILL_CMD% 40712)
del "C:\Users\Admin\Desktop\vasanth_25mem4r27\SHC-Research\research\validation_images\v20261106_01\raw_solver\fluent_slit_32_5eb66e5c\cleanup-fluent-DESKTOP-GL2ERH7-39888.bat"
