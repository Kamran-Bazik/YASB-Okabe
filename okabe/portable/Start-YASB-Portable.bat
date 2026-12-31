@echo off
rem Starts this portable YASB with the settings in the "config" folder next to this file,
rem instead of %USERPROFILE%\.config\yasb. Close any other YASB first, or you get two bars.
set "YASB_CONFIG_HOME=%~dp0config"
start "" "%~dp0yasb-Okabe.exe"
