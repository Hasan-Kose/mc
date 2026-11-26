@echo off
setlocal EnableExtensions
cd /d "%~dp0"
title Hard Survival - Paper 26.2

rem ============================================================================
rem  Hard Survival - Paper 26.2 baslatici (Windows 11, Java 25)
rem  NOT: Bu dosya bilerek ASCII (Turkce karakter yok): cmd kod sayfasina bagli bozulma olmasin.
rem
rem  Ne yapar:
rem   1) Aikar G1 bayraklariyla sunucuyu baslatir (Java 25'te dogrulandi, uyari vermiyor).
rem   2) Sunucu kapaninca karar verir:
rem        - /stop (cikis kodu 0)              : yeniden baslatmaz, pencere acik kalir
rem        - /restart veya Paper bekcisi cokmesi: yeniden baslatir (spigot.yml restart-script)
rem        - JVM cokmesi / OOM (cikis kodu != 0): BEKLEME sn sonra yeniden baslatir
rem        - durdur.txt dosyasi varsa          : hicbir durumda yeniden baslatmaz
rem   3) Art arda cok hizli coken sunucuyu (HIZLI_SURE sn'den kisa, HIZLI_LIMIT kez) sonsuz
rem      dongude yeniden baslatmaz.
rem
rem  spigot.yml'de "restart-script: start.bat" olmalidir. Spigot, /restart sirasinda bu dosyayi
rem  "cmd /c start start.bat" ile yeniden calistirir; calisan dongu zaten yeniden baslatacagi icin
rem  o ikinci kopya HS_DONGU degiskenini gorup yalnizca bayrak dosyasi birakip kapanir.
rem ============================================================================

rem --- Spigot'un yeniden baslatma cagrisi: sunucuyu ikinci kez BASLATMA ---
if defined HS_DONGU (
    echo.>"%~dp0yeniden_baslat.bayrak"
    exit
)
set "HS_DONGU=1"

rem --- Ayarlar -----------------------------------------------------------------
rem  RAM: 16 GB makinede sunucuya 8 GB (Windows, tarayici, Discord ve JVM'in yigin disi bellegi
rem  icin ~8 GB birakir). Gorev Yoneticisi'nde bos bellek hep 5 GB'in ustundeyse 10G yapilabilir.
set "RAM=8G"
set "JAR=paper.jar"
set "BEKLEME=10"
set "HIZLI_SURE=120"
set "HIZLI_LIMIT=3"
set "HIZLI=0"

rem --- Jar ve Java denetimi ----------------------------------------------------
if not exist "%JAR%" for %%F in (paper-*.jar) do set "JAR=%%F"
if not exist "%JAR%" (
    echo [HATA] Paper jar dosyasi bulunamadi: %JAR%
    echo        Dosya adi paper.jar veya paper-*.jar olmali, ya da bu dosyadaki JAR satirini duzeltin.
    pause
    exit /b 1
)
where java >nul 2>nul
if errorlevel 1 (
    echo [HATA] java bulunamadi. Java 25 kurun ve PATH'e ekleyin.
    pause
    exit /b 1
)

rem --- JVM bayraklari (Aikar, https://docs.papermc.io/paper/aikars-flags) -------
rem  Kullanilmayanlar (Java 25'te "Unrecognized VM option" ile JVM'i acmaz): UseBiasedLocking,
rem  UseParNewGC, UseConcMarkSweepGC, AggressiveOpts. -Xloggc ve PrintGCDetails eskidir (-Xlog:gc kullanin).
set "JVM=-Xms%RAM% -Xmx%RAM%"
set "JVM=%JVM% -XX:+UseG1GC -XX:+ParallelRefProcEnabled -XX:MaxGCPauseMillis=200"
set "JVM=%JVM% -XX:+UnlockExperimentalVMOptions -XX:+DisableExplicitGC -XX:+AlwaysPreTouch"
set "JVM=%JVM% -XX:G1NewSizePercent=30 -XX:G1MaxNewSizePercent=40 -XX:G1HeapRegionSize=8M"
set "JVM=%JVM% -XX:G1ReservePercent=20 -XX:G1HeapWastePercent=5 -XX:G1MixedGCCountTarget=4"
set "JVM=%JVM% -XX:InitiatingHeapOccupancyPercent=15 -XX:G1MixedGCLiveThresholdPercent=90"
set "JVM=%JVM% -XX:G1RSetUpdatingPauseTimePercent=5 -XX:SurvivorRatio=32 -XX:+PerfDisableSharedMem"
set "JVM=%JVM% -XX:MaxTenuringThreshold=1 -Dusing.aikars.flags=https://mcflags.emc.gs -Daikars.new.flags=true"
rem  Java 24+ yerel kod uyarilarini (netty, sqlite, jna) susturur; Java 21+ icin gecerli bayrak.
set "JVM=%JVM% --enable-native-access=ALL-UNNAMED -Dfile.encoding=UTF-8"
rem  Istege bagli (Java 25'te urun bayragi, bellek kazandirir; Paper 26.2 + 85 eklentiyle denenmedi):
rem  set "JVM=%JVM% -XX:+UseCompactObjectHeaders"

:basla
del "yeniden_baslat.bayrak" >nul 2>nul
call :zaman T0
echo.
echo [%date% %time%] Sunucu baslatiliyor. RAM: %RAM%, jar: %JAR%
java %JVM% -jar "%JAR%" --nogui
set "KOD=%ERRORLEVEL%"
call :zaman T1
echo [%date% %time%] Sunucu kapandi. Cikis kodu: %KOD%

rem  Spigot'un yeniden baslatma kopyasinin bayrak dosyasini birakmasi icin kisa bekleme
ping -n 6 127.0.0.1 >nul

if exist "durdur.txt" goto :durdur_dosyasi
if exist "yeniden_baslat.bayrak" goto :tekrar
if "%KOD%"=="0" goto :temiz

rem --- Beklenmeyen kapanis (cokme): hizli art arda cokmeyi say ---
set /a SURE=T1-T0
if %SURE% LSS %HIZLI_SURE% (set /a HIZLI+=1) else (set "HIZLI=0")
if %HIZLI% GEQ %HIZLI_LIMIT% goto :cok_hizli
echo [UYARI] Beklenmeyen kapanis. %BEKLEME% saniye sonra yeniden baslatilacak. Durdurmak icin Ctrl+C.
set /a PN=BEKLEME+1
ping -n %PN% 127.0.0.1 >nul
goto :basla

:tekrar
echo [BILGI] Yeniden baslatma istendi (/restart veya bekci). Sunucu yeniden baslatiliyor.
goto :basla

:temiz
echo [BILGI] Temiz kapanis (/stop). Yeniden baslatma yok. Tekrar acmak icin start.bat calistirin.
pause
exit /b 0

:durdur_dosyasi
echo [BILGI] durdur.txt bulundu: yeniden baslatma yok. Yeniden acmak icin durdur.txt dosyasini silin.
pause
exit /b %KOD%

:cok_hizli
echo [HATA] Sunucu %HIZLI_SURE% saniyeden kisa surede %HIZLI% kez ust uste coktu. Dongu durduruldu.
echo        logs\latest.log dosyasina bakin; sorunu giderip start.bat'i yeniden calistirin.
pause
exit /b %KOD%

rem --- Alt yordam: Unix zamani (sn): %1 degiskeni (Windows 11'de PowerShell vardir) ---
:zaman
for /f %%A in ('powershell -NoProfile -Command "[int][DateTimeOffset]::UtcNow.ToUnixTimeSeconds()"') do set "%~1=%%A"
exit /b 0
