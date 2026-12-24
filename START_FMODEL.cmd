@echo off
setlocal
cd /d "%~dp0"
set "DOTNET_ROOT=%~dp0runtime\dotnet"
set "DOTNET_MULTILEVEL_LOOKUP=0"
set "DOTNET_PROCESSOR_COUNT=2"
"%~dp0tools\FModel\FModel.exe"
