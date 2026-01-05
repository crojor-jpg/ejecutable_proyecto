@echo off
echo ===============================================
echo  Despliegue del Entorno Semantico - TFG
echo ===============================================
echo.

REM Cambiar al directorio del proyecto
cd /d C:\ejecutable_proyecto

REM Ejecutar el script PowerShell ignorando la politica de ejecucion
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "setup_entorno.ps1"

echo.
echo ===============================================
echo  Proceso finalizado
echo ===============================================
pause
