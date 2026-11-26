@echo off
setlocal
rem ============================================================================
rem  Hard Survival kurulumunu GERI AL (kurulum.ps1 -GeriAl). NOT: dosya bilerek ASCII.
rem  kurulum.ps1 -Uygula her calistiginda bu dosyayi ve kendisini yedek klasorune kopyalar:
rem    <sunucu>\_duzenleme-yedekleri\hs-oncesi-<tarih>\geri_al.bat
rem  Oradan cift tiklayin ya da:  geri_al.bat "<yedek klasoru>" [/evet]
rem  Yalnizca manifest.tsv'deki dosyalar geri yuklenir (oyuncu verisine dokunulmaz).
rem  Betigin olusturdugu dosyalar SILINMEZ, yedek klasorundeki geri-alma-...-kaldirilanlar
rem  klasorune tasinir. Sunucu KAPALI olmalidir.
rem ============================================================================
set "YEDEK=%~1"
if "%YEDEK%"=="" if exist "%~dp0manifest.tsv" set "YEDEK=%~dp0."
if "%YEDEK%"=="" (
    echo [HATA] Yedek klasoru verilmedi ve bu klasorde manifest.tsv yok.
    echo        Kullanim: geri_al.bat "C:\sunucu\_duzenleme-yedekleri\hs-oncesi-<tarih>"
    if not defined HS_BEKLEME_YOK pause
    exit /b 2
)
rem Sondaki \ isareti tirnagi kacirmasin
if "%YEDEK:~-1%"=="\" set "YEDEK=%YEDEK%."
if not exist "%~dp0kurulum.ps1" (
    echo [HATA] kurulum.ps1 bu dosyanin yaninda yok: %~dp0
    if not defined HS_BEKLEME_YOK pause
    exit /b 2
)
set "PS=%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe"
if not exist "%PS%" set "PS=powershell.exe"

echo --- 1/2 Geri alinacaklar listeleniyor (hicbir dosya degismez) ---
"%PS%" -NoProfile -NonInteractive -ExecutionPolicy Bypass -File "%~dp0kurulum.ps1" -GeriAl -YedekKlasoru "%YEDEK%"
if errorlevel 1 (
    echo [HATA] Liste olusturulamadi; geri alma yapilmadi.
    if not defined HS_BEKLEME_YOK pause
    exit /b 2
)
if /i "%~2"=="/evet" goto :uygula
choice /C EH /M "Yukaridaki dosyalar yedekten geri yuklensin mi (E=evet, H=hayir)"
if errorlevel 2 (
    echo Vazgecildi. Hicbir dosya degismedi.
    exit /b 0
)
:uygula
echo --- 2/2 Geri aliniyor ---
"%PS%" -NoProfile -NonInteractive -ExecutionPolicy Bypass -File "%~dp0kurulum.ps1" -GeriAl -Uygula -YedekKlasoru "%YEDEK%"
set "KOD=%ERRORLEVEL%"
echo Cikis kodu: %KOD%  (0 basarili, 2 on kosul yok, 3 bazi dosyalar geri alinamadi)
if not defined HS_BEKLEME_YOK pause
exit /b %KOD%
