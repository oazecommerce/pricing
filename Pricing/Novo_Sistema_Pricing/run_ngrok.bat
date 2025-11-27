@echo off
echo Iniciando Ngrok...
echo.
call ngrok http 8501
echo.
echo Se o ngrok fechou, veja o erro acima.
pause
