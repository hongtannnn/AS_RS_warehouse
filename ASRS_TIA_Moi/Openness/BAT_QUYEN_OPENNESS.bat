@echo off
rem Chuot phai file nay -> Run as administrator
rem Them tai khoan hien tai vao nhom "Siemens TIA Openness"
net localgroup "Siemens TIA Openness" %USERNAME% /add
echo.
echo Neu bao "completed successfully": DANG XUAT Windows roi dang nhap lai
echo (hoac khoi dong lai may) de quyen co hieu luc.
pause
