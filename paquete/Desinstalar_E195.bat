@echo off
title E-195 X-Crafts - Touch Portal - Desinstalador / Uninstaller
cd /d "%~dp0"
if not exist "%~dp0archivos\desinstalar.ps1" (
  echo.
  echo  No encuentro la carpeta "archivos". Descomprime el zip entero ^(boton derecho ^> Extraer todo^).
  echo  No trobo la carpeta "archivos". Descomprimeix el zip sencer ^(boto dret ^> Extreu-ho tot^).
  echo  Dossier "archivos" introuvable. Decompressez tout le zip ^(clic droit ^> Extraire tout^).
  echo  Folder "archivos" not found. Unzip the whole zip first ^(right click ^> Extract All^).
  echo  Ordner "archivos" nicht gefunden. Entpacken Sie das ganze Zip ^(Rechtsklick ^> Alle extrahieren^).
  echo  Cartella "archivos" non trovata. Estrai tutto lo zip ^(tasto destro ^> Estrai tutto^).
  echo  Pasta "archivos" nao encontrada. Descompacte o zip inteiro ^(botao direito ^> Extrair tudo^).
  echo.
  echo  ^>^> Desinstalar_E195.bat
  echo.
  pause
  exit /b 1
)
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0archivos\desinstalar.ps1"
rem El .ps1 ya pide Intro en el idioma elegido (salida 0 o 10).
if errorlevel 11 goto pausa
if errorlevel 10 goto fin
if errorlevel 1 goto pausa
goto fin
:pausa
echo.
pause
:fin
