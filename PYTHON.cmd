@echo off
setlocal
set "DOTNET_ROOT=%~dp0runtime\dotnet"
set "DOTNET_MULTILEVEL_LOOKUP=0"
set "DOTNET_PROCESSOR_COUNT=2"
set "OMP_NUM_THREADS=1"
set "OPENBLAS_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "PYTHONUTF8=1"
set "PYTHONDONTWRITEBYTECODE=1"
"%~dp0runtime\python\python.exe" %*
exit /b %errorlevel%
