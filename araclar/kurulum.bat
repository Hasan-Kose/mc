@echo off
setlocal
rem ============================================================================
rem  Hard Survival kurulum betigi baslatici (Windows PowerShell 5.1, ek kurulum gerekmez)
rem  NOT: Bu dosya bilerek ASCII (Turkce karakter yok).
rem
rem  Varsayilan: KURU CALISTIRMA - hicbir sunucu dosyasi degismez, yapilacaklar listelenir.
rem    kurulum.bat                          kuru calistirma
rem    kurulum.bat -Uygula                  yedek + kopyalama (sunucu kapali olmali)
rem    kurulum.bat -Uygula -SunucuyuDurdur  calisan Paper'a Ctrl+C gonderip kapanmasini bekler
rem  Ayarlar (sunucu yolu vb.) kurulum.ps1 dosyasinin basindaki AYARLAR bolumundedir;
rem  komut satirindan da verilebilir:  -SunucuYolu "D:\sunucu"   (sonda \ olmadan)
rem  Cikis kodu: 0 basarili, 1 hata - geri alindi, 2 on kosul yok - hicbir sey degismedi,
rem              3 geri alma da tam yapilamadi
rem ============================================================================
set "PS=%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe"
if not exist "%PS%" set "PS=powershell.exe"
"%PS%" -NoProfile -NonInteractive -ExecutionPolicy Bypass -File "%~dp0kurulum.ps1" %*
set "KOD=%ERRORLEVEL%"
echo.
echo Cikis kodu: %KOD%  (0 basarili, 1 hata-geri alindi, 2 on kosul yok-degisiklik yok, 3 geri alma eksik)
if not defined HS_BEKLEME_YOK timeout /t 120
exit /b %KOD%
