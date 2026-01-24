@echo off
title Sistema Importadora Tushar

REM Ir a la carpeta del proyecto
cd /d C:\Users\Importadora Tushar\OneDrive\Documents\GitHub\Imp-Tushar-Final

REM Ejecutar Django
start cmd /k python manage.py runserver

REM Esperar 5 segundos
timeout /t 5 > nul

REM Abrir Chrome en el home
start chrome http://127.0.0.1:8000/

exit
