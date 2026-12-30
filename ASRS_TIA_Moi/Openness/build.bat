@echo off
rem Bien dich AsrsHmiTool.exe (khong can Visual Studio)
set API=D:\tiaportal_v17\Portal V17\PublicAPI\V17
set CSC=C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe
cd /d "%~dp0"
"%CSC%" /nologo /platform:x64 /target:exe /out:AsrsHmiTool.exe ^
  /reference:"%API%\Siemens.Engineering.dll" ^
  /reference:"%API%\Siemens.Engineering.Hmi.dll" ^
  AsrsHmiTool.cs
