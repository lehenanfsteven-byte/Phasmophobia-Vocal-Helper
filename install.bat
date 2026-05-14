@echo off
title Phasmo Vocal Helper - Installation
color 0A

echo ============================================
echo    Phasmo Vocal Helper - Installation
echo ============================================
echo.

:: Verifie si Python est installe
python --version >nul 2>&1
IF %ERRORLEVEL% NEQ 0 (
    echo [!] Python n'est pas installe.
    echo [*] Telechargement de Python 3.12...
    echo.

    :: Telecharge l'installeur Python 3.12
    curl -o python_installer.exe https://www.python.org/ftp/python/3.12.0/python-3.12.0-amd64.exe

    echo [*] Installation de Python en cours...
    echo     /!\ Attends que l'installation se termine /!\
    echo.

    :: Installe Python silencieusement avec pip et ajout au PATH
    python_installer.exe /quiet InstallAllUsers=0 PrependPath=1 Include_pip=1

    :: Supprime l'installeur
    del python_installer.exe

    echo [+] Python installe !
    echo.

    :: Recharge le PATH pour que python soit accessible
    call refreshenv >nul 2>&1
) ELSE (
    echo [+] Python detecte !
)

echo.
echo [*] Installation des dependances...
pip install SpeechRecognition pipwin
pipwin install pyaudio

echo.
echo ============================================
echo [+] Installation terminee !
echo [*] Lancement de Phasmo Vocal Helper...
echo ============================================
echo.

python phasmo_gui.py

pause
