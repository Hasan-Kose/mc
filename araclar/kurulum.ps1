#Requires -Version 5.1
<#
.SYNOPSIS
  Hard Survival paketi kurulum betiği: 00_KURULUM.md §0.2 (yedek) ve §3 (kopyalama tablosu) adımlarını otomatikleştirir.

.DESCRIPTION
  Varsayılan kip KURU ÇALIŞTIRMA'dır: hiçbir sunucu dosyası değişmez, yalnızca yapılacaklar listelenir
  (günlük %TEMP% altına yazılır). Dosyaları gerçekten kopyalamak için -Uygula verin.

  Sıra: ön koşullar -> tablo ayrıştırma ve plan -> (isteğe bağlı) sunucuyu zarifçe durdurma -> tam yedek ve doğrulama
        -> kopyalama ("DEGISTIR" koruması ile) -> doğrulama (özet, DEGISTIR taraması, YAML) -> fark raporu -> ELLE YAPILACAKLAR.
  Hata olursa yapılan değişiklikler yedekten otomatik geri alınır. Sunucu hiçbir durumda BAŞLATILMAZ.
  Ağ erişimi yoktur; oyuncu verisine (playerdata, userdata, *.db, Votifier\rsa, dünya klasörleri) dokunulmaz.

  Çıkış kodları: 0 başarılı · 1 hata, değişiklikler geri alındı · 2 ön koşul sağlanmadı, hiçbir sunucu dosyası değişmedi
                 · 3 geri alma da tam yapılamadı (günlüğe ve docs/KURULUM_BETIGI.md'ye bakın).

.EXAMPLE
  powershell -NoProfile -ExecutionPolicy Bypass -File kurulum.ps1                      # kuru çalıştırma
  powershell -NoProfile -ExecutionPolicy Bypass -File kurulum.ps1 -Uygula -SunucuyuDurdur
  powershell -NoProfile -ExecutionPolicy Bypass -File kurulum.ps1 -GeriAl -YedekKlasoru "C:\sunucu\_duzenleme-yedekleri\hs-oncesi-..." [-Uygula]
#>
[CmdletBinding()]
param(
    # ============================== AYARLAR (yalnızca burayı düzenleyin) ==============================
    # Sunucu klasörü: içinde plugins\ ve server.properties bulunan klasör.
    [string]$SunucuYolu = 'C:\sunucu',
    # Bu deponun (Hasan-Kose/mc) klonu. Boş bırakılırsa betiğin bir üst klasörü (deponun kökü) kullanılır.
    # Paket klasörünün kendisi (...\sunucu\plugins\_HardSurvival-Paket) de verilebilir.
    [string]$PaketYolu = '',
    # Paper sürecini tanıma: java/javaw süreçlerinin komut satırında bu düzenli ifade aranır (büyük/küçük harf duyarsız).
    [string]$PaperJarDeseni = 'paper[^\\/"]*\.jar',
    [string[]]$JavaSurecAdlari = @('java', 'javaw'),
    # -SunucuyuDurdur: Ctrl+C gönderildikten sonra Paper'ın kaydedip kapanması için beklenecek en uzun süre (sn).
    # Süre dolarsa betik HATA verip durur; süreç zorla ÖLDÜRÜLMEZ.
    [int]$DurdurmaBeklemeSn = 300,
    # Yedek + kopya için gereken alana ek olarak diskte boş kalması istenen alan (MB).
    [int]$EkBosAlanMB = 1024,
    # YAML söz dizimi denetimi için Python komutu (bulunamazsa ya da PyYAML yoksa denetim atlanır, günlüğe yazılır).
    [string[]]$PythonKomutu = @('py', '-3'),
    # Sunucu kökünde ASLA üzerine yazılmayan, yalnızca <ad>.YENI olarak yanına konan dosyalar.
    [string[]]$RiskliKokDosyalari = @('start.bat', 'server.properties'),
    # ============================== ÇALIŞMA KİPİ ==============================
    # Verilmezse KURU ÇALIŞTIRMA: hiçbir dosya değişmez.
    [switch]$Uygula,
    # Paper çalışıyorsa Ctrl+C ile zarifçe kapatmayı dener (zorla öldürme yok).
    [switch]$SunucuyuDurdur,
    # Kurulumu geri al (manifestteki dosyaları yedekten geri yükler). -YedekKlasoru gerekir.
    [switch]$GeriAl,
    [string]$YedekKlasoru = ''
)

Set-StrictMode -Version 2.0
$ErrorActionPreference = 'Stop'

# ------------------------------------------------------------------ genel durum
$script:Windows = ([Environment]::OSVersion.Platform -eq [PlatformID]::Win32NT)
$script:Sep = [IO.Path]::DirectorySeparatorChar
$script:Utf8 = New-Object System.Text.UTF8Encoding($false)
$script:Utf8Siki = New-Object System.Text.UTF8Encoding($false, $true)
$script:Latin1 = [Text.Encoding]::GetEncoding(28591)
$script:Zaman = Get-Date -Format 'yyyy-MM-dd_HHmmss'
$script:GunlukYolu = $null
$script:GunlukTampon = New-Object System.Collections.Generic.List[string]
$script:Cikis = 0
$script:YerTutucu = 'DEGISTIR'
$script:Turler = @('yeni', 'üzerine yaz', 'yama', 'konsol')
$script:Kokler = @('plugins/', 'duzeltmeler/', 'kurulum/')
$script:KokOnek = 'duzeltmeler/_sunucu_koku/'
$script:Kopyalanmaz = @('duzeltmeler/BENIOKU.md')
$script:AnahtarRegex = New-Object regex('^( *)((?:- +)?)("(?:[^"\\]|\\.)*"|''[^'']*''|[^\s#''"][^:#]*?)\s*:(?:\s|$)')
$script:OzellikRegex = New-Object regex('^\s*([^#!=:\s][^=:]*?)\s*[=:]')
# Test kancası (yalnızca docs/KURULUM_BETIGI.md'deki testler için): HS_TEST=DEGISTIR_ON_DENETIM_YOK
$script:TestKip = [Environment]::GetEnvironmentVariable('HS_TEST')

# ------------------------------------------------------------------ günlük
function Yaz {
    param([string]$Seviye, [string]$Mesaj, [switch]$SadeceGunluk)
    $satir = '{0} [{1}] {2}' -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $Seviye, $Mesaj
    if (-not $SadeceGunluk) {
        $renk = 'Gray'
        switch ($Seviye) {
            'HATA' { $renk = 'Red' } 'UYARI' { $renk = 'Yellow' } 'TAMAM' { $renk = 'Green' }
            'ADIM' { $renk = 'Cyan' } 'KURU' { $renk = 'Magenta' } 'ELLE' { $renk = 'White' }
        }
        Write-Host ('[{0}] {1}' -f $Seviye, $Mesaj) -ForegroundColor $renk
    }
    if ($script:GunlukYolu) {
        try { [IO.File]::AppendAllText($script:GunlukYolu, $satir + "`r`n", $script:Utf8) }
        catch {
            # Günlük yazılamıyorsa (ör. disk dolu) betik yine de güvenli biçimde sürer; çıktı ekranda kalır.
            Write-Host "[UYARI] Günlük dosyasına yazılamıyor ($($_.Exception.Message)); günlük yalnızca ekranda." -ForegroundColor Yellow
            $script:GunlukYolu = $null
        }
    }
    else { [void]$script:GunlukTampon.Add($satir) }
}

function Gunluk-Baslat([string]$Yol) {
    [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($Yol))
    $bom = New-Object System.Text.UTF8Encoding($true)
    [IO.File]::WriteAllText($Yol, '', $bom)
    $script:GunlukYolu = $Yol
    foreach ($s in $script:GunlukTampon) { [IO.File]::AppendAllText($Yol, $s + "`r`n", $script:Utf8) }
    $script:GunlukTampon.Clear()
}

# ------------------------------------------------------------------ yol yardımcıları
function Temiz-Yol([string]$Yol) {
    $y = $Yol.Trim().Trim('"').Trim()
    if ($y -eq '') { return '' }
    $y = [IO.Path]::GetFullPath($y)
    $kok = [IO.Path]::GetPathRoot($y)
    if ($y.Length -gt $kok.Length) { $y = $y.TrimEnd('\', '/') }
    return $y
}

function Yol-Birlestir([string]$Taban, [string]$Goreli) {
    $g = $Goreli -replace '[\\/]', [string]$script:Sep
    return [IO.Path]::GetFullPath([IO.Path]::Combine($Taban, $g))
}

function Goreli-Yol([string]$Taban, [string]$Tam) {
    $t = [IO.Path]::GetFullPath($Taban).TrimEnd('\', '/') + $script:Sep
    $f = [IO.Path]::GetFullPath($Tam)
    $k = [StringComparison]::Ordinal
    if ($script:Windows) { $k = [StringComparison]::OrdinalIgnoreCase }
    if (-not $f.StartsWith($t, $k)) { throw "Yol taban klasörün dışında: $Tam" }
    return $f.Substring($t.Length).Replace('\', '/')
}

# 'plugins/../bukkit.yml' -> 'bukkit.yml'; kök dışına çıkan yol hata.
function Normal-Goreli([string]$Goreli) {
    $y = New-Object System.Collections.Generic.List[string]
    foreach ($p in ($Goreli -split '[\\/]')) {
        if ($p -eq '' -or $p -eq '.') { continue }
        if ($p -eq '..') {
            if ($y.Count -eq 0) { throw "Sunucu kökünün dışına çıkan yol: $Goreli" }
            $y.RemoveAt($y.Count - 1)
        } else { $y.Add($p) }
    }
    return ($y -join '/')
}

function Ust-Goreli([string]$Goreli) {
    $i = $Goreli.LastIndexOf('/')
    if ($i -lt 0) { return '' }
    return $Goreli.Substring(0, $i)
}

function Ad-Goreli([string]$Goreli) {
    $i = $Goreli.LastIndexOf('/')
    return $Goreli.Substring($i + 1)
}

# ------------------------------------------------------------------ dosya yardımcıları
function Sha256-Bayt([byte[]]$Bayt) {
    $h = [Security.Cryptography.SHA256]::Create()
    try { return ([BitConverter]::ToString($h.ComputeHash($Bayt))).Replace('-', '') } finally { $h.Dispose() }
}

function Sha256-Dosya([string]$Yol) {
    return Sha256-Bayt ([IO.File]::ReadAllBytes($Yol))
}

function Metin-Oku([string]$Yol) {
    $b = [IO.File]::ReadAllBytes($Yol)
    return Metin-Coz $b
}

# Katı UTF-8 çözümü; geçersiz baytta $null (dosya metin olarak düzenlenmez).
function Metin-Coz([byte[]]$Bayt) {
    $bom = ($Bayt.Length -ge 3 -and $Bayt[0] -eq 0xEF -and $Bayt[1] -eq 0xBB -and $Bayt[2] -eq 0xBF)
    $bas = 0
    if ($bom) { $bas = 3 }
    try { $m = $script:Utf8Siki.GetString($Bayt, $bas, $Bayt.Length - $bas) } catch { return $null }
    return New-Object psobject -Property @{ Bom = $bom; Metin = $m }
}

function Yer-Tutucu-Var([byte[]]$Bayt) {
    return $script:Latin1.GetString($Bayt).Contains($script:YerTutucu)
}

function Dosya-Listele([string]$Kok) {
    # Klasör bağlantılarına (junction/symlink) girilmez (robocopy /XJ ile aynı davranış).
    $sonuc = New-Object System.Collections.Generic.List[object]
    $yigin = New-Object System.Collections.Generic.Stack[string]
    $yigin.Push($Kok)
    while ($yigin.Count -gt 0) {
        $d = $yigin.Pop()
        foreach ($f in [IO.Directory]::GetFiles($d)) {
            $fi = New-Object IO.FileInfo($f)
            [void]$sonuc.Add((New-Object psobject -Property @{ Yol = $fi.FullName; Boyut = $fi.Length }))
        }
        foreach ($a in [IO.Directory]::GetDirectories($d)) {
            $di = New-Object IO.DirectoryInfo($a)
            if (($di.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0) {
                Yaz 'UYARI' "Klasör bağlantısı yedeğe alınmadı (bağlantı hedefi değişmez): $a"
                continue
            }
            $yigin.Push($a)
        }
    }
    return , $sonuc
}

function Dosya-Kilitli([string]$Yol) {
    try { $fs = [IO.File]::Open($Yol, 'Open', 'Read', 'None'); $fs.Close(); return $false } catch { return $true }
}

# ------------------------------------------------------------------ korunan yollar (betik bunlara ASLA yazmaz)
function Korunan-Yol([string]$Goreli, [string[]]$Dunyalar) {
    $parcalar = $Goreli.ToLowerInvariant().Split('/')
    if ($parcalar -contains 'userdata' -or $parcalar -contains 'playerdata') { return 'oyuncu verisi klasörü' }
    if ($Goreli.ToLowerInvariant().Contains('votifier/rsa')) { return 'Votifier\rsa' }
    $ad = $parcalar[$parcalar.Length - 1]
    foreach ($u in @('.db', '.db-journal', '.db-wal', '.sqlite', '.sqlite3', '.mv.db', '.h2.db', '.dat', '.mca')) {
        if ($ad.EndsWith($u)) { return "veri dosyası ($u)" }
    }
    foreach ($d in $Dunyalar) { if ($parcalar[0] -eq $d.ToLowerInvariant()) { return "dünya klasörü ($d)" } }
    return $null
}

function Dunya-Klasorleri([string]$SunucuKok) {
    $l = New-Object System.Collections.Generic.List[string]
    foreach ($a in [IO.Directory]::GetDirectories($SunucuKok)) {
        if ([IO.File]::Exists([IO.Path]::Combine($a, 'level.dat'))) { [void]$l.Add([IO.Path]::GetFileName($a)) }
    }
    return , $l
}

# ------------------------------------------------------------------ tablo ayrıştırma (00_KURULUM.md §3.1)
function Tablo-Oku([string]$KurulumMd) {
    $satirlar = New-Object System.Collections.Generic.List[object]
    $no = 0
    foreach ($s in [IO.File]::ReadAllLines($KurulumMd, $script:Utf8)) {
        $no++
        if (-not $s.StartsWith('| `')) { continue }
        $h = @($s.Trim().Trim('|').Split('|') | ForEach-Object { $_.Trim() })
        if ($h.Count -lt 4) { continue }
        $m = [regex]::Match($h[0], '^`([^`]+)`$')
        if (-not $m.Success) { continue }
        $kaynak = $m.Groups[1].Value
        $uygun = $false
        foreach ($k in $script:Kokler) { if ($kaynak.StartsWith($k)) { $uygun = $true } }
        if (-not $uygun) { continue }
        [void]$satirlar.Add((New-Object psobject -Property @{
                    No = $no; Desen = $kaynak; Adet = $h[1]; Hedef = $h[2].Trim('`'); Tur = $h[3]
                }))
    }
    return , $satirlar
}

# {a,b} kümelerini açar (iç içe değil).
function Genislet([string]$Desen) {
    $m = [regex]::Match($Desen, '\{([^{}]*)\}')
    if (-not $m.Success) { return , @($Desen) }
    $sonuc = New-Object System.Collections.Generic.List[string]
    foreach ($secenek in $m.Groups[1].Value.Split(',')) {
        foreach ($x in (Genislet ($Desen.Substring(0, $m.Index) + $secenek + $Desen.Substring($m.Index + $m.Length)))) {
            [void]$sonuc.Add($x)
        }
    }
    return , $sonuc.ToArray()
}

function Desen-Eslesen([string]$PaketKok, [string]$Desen) {
    $bulunan = New-Object 'System.Collections.Generic.SortedSet[string]' ([StringComparer]::Ordinal)
    foreach ($d in (Genislet $Desen)) {
        $ust = Ust-Goreli $d
        $ad = Ad-Goreli $d
        $ustTam = Yol-Birlestir $PaketKok $ust
        if ($ad.Contains('*') -or $ad.Contains('?')) {
            if ([IO.Directory]::Exists($ustTam)) {
                foreach ($f in [IO.Directory]::GetFiles($ustTam)) {
                    $n = [IO.Path]::GetFileName($f)
                    if ($n -like $ad) { [void]$bulunan.Add("$ust/$n") }
                }
            }
        } elseif ([IO.File]::Exists((Yol-Birlestir $PaketKok $d))) { [void]$bulunan.Add($d) }
    }
    return , @($bulunan)
}

function Ic-Yolu([string]$PaketGoreli) {
    if ($PaketGoreli.StartsWith($script:KokOnek)) { return '../' + $PaketGoreli.Substring($script:KokOnek.Length) }
    return $PaketGoreli.Substring($PaketGoreli.IndexOf('/') + 1)
}

function Paket-Dosyalari([string]$PaketKok) {
    $d = New-Object 'System.Collections.Generic.SortedSet[string]' ([StringComparer]::Ordinal)
    foreach ($k in @('plugins', 'duzeltmeler', 'kurulum')) {
        $tam = Yol-Birlestir $PaketKok $k
        if (-not [IO.Directory]::Exists($tam)) { continue }
        foreach ($f in [IO.Directory]::GetFiles($tam, '*', [IO.SearchOption]::AllDirectories)) {
            $g = Goreli-Yol $PaketKok $f
            if ($script:Kopyalanmaz -notcontains $g) { [void]$d.Add($g) }
        }
    }
    return , @($d)
}

# ------------------------------------------------------------------ plan
function Plan-Olustur($Satirlar, [string]$PaketKok, [string]$SunucuKok, $Dunyalar) {
    $plan = New-Object System.Collections.Generic.List[object]
    $konsol = New-Object System.Collections.Generic.List[object]
    $hatalar = New-Object System.Collections.Generic.List[string]
    $gorulen = @{}
    foreach ($s in $Satirlar) {
        if ($script:Turler -notcontains $s.Tur) { [void]$hatalar.Add("satır $($s.No): bilinmeyen tür '$($s.Tur)' ($($s.Desen))"); continue }
        $dosyalar = Desen-Eslesen $PaketKok $s.Desen
        if ($dosyalar.Count -eq 0) { [void]$hatalar.Add("satır $($s.No): tabloda olup pakette olmayan: $($s.Desen)"); continue }
        if ($s.Adet -notmatch '^\d+$' -or [int]$s.Adet -ne $dosyalar.Count) {
            [void]$hatalar.Add("satır $($s.No): adet '$($s.Adet)' ama pakette $($dosyalar.Count) dosya var: $($s.Desen)")
        }
        foreach ($f in $dosyalar) {
            if ($gorulen.ContainsKey($f)) { [void]$hatalar.Add("satır $($s.No): $f zaten satır $($gorulen[$f]) içinde") }
            $gorulen[$f] = $s.No
        }
        if ($s.Tur -eq 'konsol') {
            foreach ($f in $dosyalar) { [void]$konsol.Add((New-Object psobject -Property @{ Satir = $s.No; Kaynak = $f; Tam = (Yol-Birlestir $PaketKok $f) })) }
            continue
        }
        foreach ($f in $dosyalar) {
            $ad = Ad-Goreli $f
            $o = New-Object psobject -Property @{
                Satir = $s.No; Tur = $s.Tur; Desen = $s.Desen; KaynakGoreli = $f; Kaynak = (Yol-Birlestir $PaketKok $f)
                HedefGoreli = ''; CanliGoreli = ''; Islem = 'KOPYA'; Neden = ''
                Durum = ''; SonBayt = $null; SonSha = ''; Degistir = $false; DegistirSatirlari = @(); Not = ''; Sonuc = ''
            }
            try {
                if ($s.Tur -eq 'yama') {
                    $canli = Normal-Goreli ('plugins/' + $s.Hedef)
                    $yanAd = "$ad.YENI"
                    if ($ad -like '*.YAMA*') { $yanAd = $ad }
                    $ust = Ust-Goreli $canli
                    $o.HedefGoreli = $yanAd
                    if ($ust) { $o.HedefGoreli = "$ust/$yanAd" }
                    $o.CanliGoreli = $canli
                    $o.Islem = 'YAN'
                    $o.Neden = 'yama: otomatik birleştirilmez'
                } else {
                    $ic = Ic-Yolu $f
                    $hedefler = Genislet $s.Hedef
                    if ($dosyalar.Count -eq 1) {
                        if ($s.Hedef -ne $ic) { [void]$hatalar.Add("satır $($s.No): tablo hedefi '$($s.Hedef)', kaynağın göreli yolu '$ic'") }
                    } else {
                        $uyan = $false
                        foreach ($h in $hedefler) { if ($ic.StartsWith($h)) { $uyan = $true } }
                        if (-not $uyan) { [void]$hatalar.Add("satır $($s.No): '$ic' tablo hedefi '$($s.Hedef)' altında değil") }
                    }
                    $rel = Normal-Goreli ('plugins/' + $ic)
                    $o.CanliGoreli = $rel
                    $o.HedefGoreli = $rel
                    if (-not $rel.StartsWith('plugins/')) {
                        $riskli = $false
                        foreach ($r in $RiskliKokDosyalari) { if ((Ad-Goreli $rel) -ieq $r) { $riskli = $true } }
                        if ($riskli) {
                            $o.HedefGoreli = "$rel.YENI"
                            $o.Islem = 'YAN'
                            $o.Neden = 'riskli sunucu kökü dosyası: üzerine yazılmaz'
                        }
                    }
                }
                $k = Korunan-Yol $o.HedefGoreli $Dunyalar
                if ($k) { [void]$hatalar.Add("satır $($s.No): hedef korunan bir yolda ($k): $($o.HedefGoreli)") }
                [void]$plan.Add($o)
            } catch {
                [void]$hatalar.Add("satır $($s.No): $f -> $($_.Exception.Message)")
            }
        }
    }
    return New-Object psobject -Property @{ Plan = $plan; Konsol = $konsol; Hatalar = $hatalar; Gorulen = $gorulen }
}

# ------------------------------------------------------------------ "DEGISTIR" koruması
function Anahtar-Yollari([string[]]$Satirlar, [bool]$Ozellik) {
    $sonuc = New-Object 'string[]' $Satirlar.Length
    $yigin = New-Object System.Collections.Generic.List[object]
    $ayrac = [string][char]1
    for ($i = 0; $i -lt $Satirlar.Length; $i++) {
        $l = $Satirlar[$i].TrimEnd("`r")
        $t = $l.Trim()
        if ($t -eq '' -or $t.StartsWith('#') -or ($Ozellik -and $t.StartsWith('!'))) { continue }
        if ($Ozellik) {
            $m = $script:OzellikRegex.Match($l)
            if ($m.Success) { $sonuc[$i] = $m.Groups[1].Value }
            continue
        }
        $m = $script:AnahtarRegex.Match($l)
        if (-not $m.Success) { continue }
        $girinti = $m.Groups[1].Length
        $anahtar = $m.Groups[3].Value
        if ($m.Groups[2].Length -gt 0) { $anahtar = '- ' + $anahtar }
        while ($yigin.Count -gt 0 -and $yigin[$yigin.Count - 1].G -ge $girinti) { $yigin.RemoveAt($yigin.Count - 1) }
        $parca = New-Object System.Collections.Generic.List[string]
        foreach ($y in $yigin) { [void]$parca.Add($y.A) }
        [void]$parca.Add($anahtar)
        $sonuc[$i] = ($parca -join $ayrac)
        [void]$yigin.Add((New-Object psobject -Property @{ G = $girinti; A = $anahtar }))
    }
    return , $sonuc
}

# Kaynaktaki her DEGISTIR satırını canlı dosyadaki AYNI anahtar yolunun satırıyla değiştirir.
function Degistir-Duzelt($KaynakMetin, [string]$CanliYol, [bool]$Ozellik) {
    $sonuc = New-Object psobject -Property @{ Tamam = $false; Bayt = $null; Satirlar = @(); Neden = '' }
    $ks = $KaynakMetin.Metin.Split([char]10)
    $idx = New-Object System.Collections.Generic.List[int]
    for ($i = 0; $i -lt $ks.Length; $i++) { if ($ks[$i].Contains($script:YerTutucu)) { [void]$idx.Add($i) } }
    if (-not [IO.File]::Exists($CanliYol)) { $sonuc.Neden = 'canlı dosya yok; gerçek değer alınamaz'; return $sonuc }
    $cm = Metin-Oku $CanliYol
    if ($null -eq $cm) { $sonuc.Neden = 'canlı dosya geçerli UTF-8 değil'; return $sonuc }
    $cs = $cm.Metin.Split([char]10)
    $ky = Anahtar-Yollari $ks $Ozellik
    $cy = Anahtar-Yollari $cs $Ozellik
    $sozluk = New-Object System.Collections.Hashtable([StringComparer]::Ordinal)
    for ($j = 0; $j -lt $cy.Length; $j++) {
        if ($null -eq $cy[$j]) { continue }
        if (-not $sozluk.ContainsKey($cy[$j])) { $sozluk[$cy[$j]] = New-Object System.Collections.Generic.List[int] }
        [void]$sozluk[$cy[$j]].Add($j)
    }
    $yeni = [string[]]$ks.Clone()
    foreach ($i in $idx) {
        $p = $ky[$i]
        if ($null -eq $p) { $sonuc.Neden = "satır $($i + 1): DEGISTIR bir anahtar satırında değil"; return $sonuc }
        $gorunen = $p.Replace([string][char]1, ' > ')
        $aday = $null
        if ($sozluk.ContainsKey($p)) { $aday = $sozluk[$p] }
        if ($null -eq $aday -or $aday.Count -ne 1) {
            $n = 0
            if ($null -ne $aday) { $n = $aday.Count }
            $sonuc.Neden = "satır $($i + 1): canlıda '$gorunen' anahtarı için $n eşleşme var (tam 1 gerekir)"
            return $sonuc
        }
        $cl = $cs[$aday[0]].TrimEnd("`r")
        if ($cl.Contains($script:YerTutucu)) { $sonuc.Neden = "satır $($i + 1): canlıdaki '$gorunen' değeri de yer tutucu"; return $sonuc }
        if ($ks[$i].EndsWith("`r")) { $cl = $cl + "`r" }
        $yeni[$i] = $cl
    }
    $govde = $script:Utf8.GetBytes([string]::Join("`n", $yeni))
    if ($KaynakMetin.Bom) { $govde = [byte[]](@(0xEF, 0xBB, 0xBF) + $govde) }
    $sonuc.Bayt = $govde
    $sonuc.Satirlar = $idx.ToArray()
    $sonuc.Tamam = $true
    return $sonuc
}

function Durum-Hesapla($Plan, [string]$SunucuKok) {
    foreach ($o in $Plan) {
        $bayt = [IO.File]::ReadAllBytes($o.Kaynak)
        $o.SonBayt = $bayt
        if (Yer-Tutucu-Var $bayt) {
            $km = Metin-Coz $bayt
            if ($null -eq $km) { $o.Durum = 'ATLA'; $o.Not = 'kaynakta DEGISTIR var ve dosya UTF-8 değil'; continue }
            $canliTam = Yol-Birlestir $SunucuKok $o.CanliGoreli
            $d = Degistir-Duzelt $km $canliTam ($o.CanliGoreli -like '*.properties')
            if (-not $d.Tamam) {
                if ($script:TestKip -eq 'DEGISTIR_ON_DENETIM_YOK') {
                    Yaz 'UYARI' "TEST KİPİ: DEGISTIR ön denetimi atlandı: $($o.HedefGoreli)"
                } else {
                    $o.Durum = 'ATLA'; $o.Not = "DEGISTIR: $($d.Neden)"; continue
                }
            } else {
                $o.SonBayt = $d.Bayt
                $o.Degistir = $true
                $o.DegistirSatirlari = $d.Satirlar
            }
        }
        $o.SonSha = Sha256-Bayt $o.SonBayt
        $hedef = Yol-Birlestir $SunucuKok $o.HedefGoreli
        if ([IO.Directory]::Exists($hedef)) { $o.Durum = 'HATA'; $o.Not = 'hedef yolda bir klasör var'; continue }
        if ([IO.File]::Exists($hedef)) {
            if ((Sha256-Dosya $hedef) -eq $o.SonSha) { $o.Durum = 'AYNI' }
            else {
                $o.Durum = 'DEGISECEK'
                if ($o.Tur -eq 'yeni' -and $o.Islem -eq 'KOPYA') { $o.Not = 'tabloya göre yeni ama canlıda var; üzerine yazılacak (yedekte)' }
            }
        } else {
            $o.Durum = 'YENI'
            if ($o.Tur -eq 'üzerine yaz' -and $o.Islem -eq 'KOPYA') { $o.Not = "tabloya göre 'üzerine yaz' ama canlıda yok; yeni oluşturulacak" }
        }
    }
}

# ------------------------------------------------------------------ Paper süreci
function Paper-Surecleri {
    $l = New-Object System.Collections.Generic.List[object]
    if ($script:Windows) {
        $adlar = @($JavaSurecAdlari | ForEach-Object { "$_.exe".ToLowerInvariant() })
        foreach ($p in @(Get-CimInstance -ClassName Win32_Process)) {
            if ($adlar -notcontains ([string]$p.Name).ToLowerInvariant()) { continue }
            $k = [string]$p.CommandLine
            if ($k -eq '' -or $k -match $PaperJarDeseni) {
                [void]$l.Add((New-Object psobject -Property @{ Id = [int]$p.ProcessId; Ad = $p.Name; Komut = $k }))
            }
        }
    } else {
        foreach ($p in @(Get-Process -Name $JavaSurecAdlari -ErrorAction SilentlyContinue)) {
            $k = ''
            try { $k = [string]$p.CommandLine } catch { $k = '' }
            if ($k -eq '' -or $k -match $PaperJarDeseni) {
                [void]$l.Add((New-Object psobject -Property @{ Id = $p.Id; Ad = $p.ProcessName; Komut = $k }))
            }
        }
    }
    return , $l
}

function Ctrl-C-Gonder([int]$SurecId) {
    if (-not $script:Windows) {
        # Yalnızca Linux testleri için: SIGINT = Ctrl+C.
        & kill -s INT $SurecId
        return ($LASTEXITCODE -eq 0)
    }
    $cocuk = @'
$ErrorActionPreference = 'Stop'
Add-Type -Namespace HsKonsol -Name K -MemberDefinition @"
[DllImport("kernel32.dll", SetLastError=true)] public static extern bool AttachConsole(uint p);
[DllImport("kernel32.dll", SetLastError=true)] public static extern bool FreeConsole();
[DllImport("kernel32.dll", SetLastError=true)] public static extern bool SetConsoleCtrlHandler(System.IntPtr h, bool a);
[DllImport("kernel32.dll", SetLastError=true)] public static extern bool GenerateConsoleCtrlEvent(uint e, uint g);
"@
[void][HsKonsol.K]::FreeConsole()
if (-not [HsKonsol.K]::AttachConsole(__PID__)) { exit 3 }
[void][HsKonsol.K]::SetConsoleCtrlHandler([System.IntPtr]::Zero, $true)
if (-not [HsKonsol.K]::GenerateConsoleCtrlEvent(0, 0)) { exit 4 }
Start-Sleep -Seconds 3
[void][HsKonsol.K]::FreeConsole()
exit 0
'@
    $cocuk = $cocuk.Replace('__PID__', [string]$SurecId)
    $b64 = [Convert]::ToBase64String([Text.Encoding]::Unicode.GetBytes($cocuk))
    $ps = [IO.Path]::Combine($env:SystemRoot, 'System32\WindowsPowerShell\v1.0\powershell.exe')
    $c = Start-Process -FilePath $ps -ArgumentList @('-NoProfile', '-NonInteractive', '-ExecutionPolicy', 'Bypass', '-EncodedCommand', $b64) -WindowStyle Hidden -Wait -PassThru
    if ($c.ExitCode -eq 0) { return $true }
    Yaz 'UYARI' "Süreç $SurecId konsoluna Ctrl+C gönderilemedi (kod $($c.ExitCode); 3 = konsola bağlanılamadı: farklı oturum/yetki ya da konsolsuz süreç)."
    # Paper GUI penceresi (konsolsuz javaw) varsa pencereyi kapatmak Paper'ı düzgün durdurur.
    $p = Get-Process -Id $SurecId -ErrorAction SilentlyContinue
    if ($p -and $p.MainWindowHandle -ne [IntPtr]::Zero) {
        Yaz 'BILGI' "Süreç $SurecId pencereli: pencereyi kapatma isteği gönderiliyor (CloseMainWindow)."
        return [bool]$p.CloseMainWindow()
    }
    return $false
}

function Sunucuyu-Durdur($Surecler, [string]$SunucuKok) {
    foreach ($s in $Surecler) {
        if ($s.Komut -eq '') { Yaz 'HATA' "Süreç $($s.Id) ($($s.Ad)) komut satırı okunamadı; Paper olup olmadığı bilinmiyor. Elle durdurun."; return $false }
    }
    # Paketteki start.bat durdur.txt görürse yeniden başlatmaz; yalnızca canlı start.bat bunu destekliyorsa oluştur.
    $bat = [IO.Path]::Combine($SunucuKok, 'start.bat')
    $durdur = [IO.Path]::Combine($SunucuKok, 'durdur.txt')
    if ([IO.File]::Exists($bat) -and ([IO.File]::ReadAllText($bat)).Contains('durdur.txt') -and -not [IO.File]::Exists($durdur)) {
        [IO.File]::WriteAllText($durdur, "Hard Survival kurulum betigi $($script:Zaman): start.bat sunucuyu yeniden baslatmasin diye olusturuldu. Sunucuyu acmadan once silin.`r`n")
        $script:DurdurTxt = $durdur
        Yaz 'BILGI' "durdur.txt oluşturuldu (start.bat döngüsü sunucuyu yeniden başlatmasın): $durdur"
    }
    foreach ($s in $Surecler) {
        Yaz 'ADIM' "Paper süreci $($s.Id) zarifçe durduruluyor (Ctrl+C; Paper kapanırken dünyaları kaydeder). Oyun içi uyarı GÖNDERİLEMEZ."
        if (-not (Ctrl-C-Gonder $s.Id)) { Yaz 'HATA' "Süreç $($s.Id) için durdurma isteği gönderilemedi. Sunucuyu konsolda 'stop' ile elle durdurun."; return $false }
    }
    $bitis = (Get-Date).AddSeconds($DurdurmaBeklemeSn)
    while ((Get-Date) -lt $bitis) {
        $simdi = Paper-Surecleri
        $kalan = @($simdi | Where-Object { $id = $_.Id; @($Surecler | Where-Object { $_.Id -eq $id }).Count -gt 0 })
        if ($kalan.Count -eq 0) { Yaz 'TAMAM' 'Paper süreci kapandı.'; Start-Sleep -Seconds 3; return $true }
        Start-Sleep -Seconds 5
    }
    Yaz 'HATA' "Paper $DurdurmaBeklemeSn sn içinde kapanmadı. Süreç zorla ÖLDÜRÜLMEDİ; konsolu kontrol edip elle durdurun ve betiği yeniden çalıştırın."
    return $false
}

# ------------------------------------------------------------------ YAML denetimi (Python + PyYAML; yoksa atlanır)
function Yaml-Denetle([string[]]$Yollar) {
    $sonuc = New-Object psobject -Property @{ Calisti = $false; Hatalar = (New-Object System.Collections.Generic.List[string]); Neden = '' }
    if ($Yollar.Count -eq 0) { $sonuc.Neden = 'denetlenecek YAML yok'; return $sonuc }
    $exe = $PythonKomutu[0]
    $pyArg = @()
    if ($PythonKomutu.Count -gt 1) { $pyArg = $PythonKomutu[1..($PythonKomutu.Count - 1)] }
    if (-not (Get-Command $exe -ErrorAction SilentlyContinue)) { $sonuc.Neden = "'$exe' bulunamadı (Python kurulu değil)"; return $sonuc }
    $tmp = [IO.Path]::GetTempPath()
    $betik = [IO.Path]::Combine($tmp, "hs-yaml-$($script:Zaman)-$PID.py")
    $liste = [IO.Path]::Combine($tmp, "hs-yaml-$($script:Zaman)-$PID.txt")
    $py = @'
import sys
try:
    import yaml
except Exception:
    print("YAML_YOK")
    sys.exit(0)
if sys.argv[1] == "--yoklama":
    print("YAML_VAR")
    sys.exit(0)
hata = 0
for p in open(sys.argv[1], encoding="utf-8-sig").read().splitlines():
    if not p:
        continue
    try:
        with open(p, encoding="utf-8-sig") as f:
            yaml.safe_load(f)
    except Exception as e:
        hata += 1
        print("HATA\t" + p + "\t" + " ".join(str(e).split())[:300])
print("BITTI\t%d" % hata)
'@
    $eskiEap = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    $eskiPy = $env:PYTHONIOENCODING
    $env:PYTHONIOENCODING = 'utf-8'
    $eskiKonsol = $null
    try { $eskiKonsol = [Console]::OutputEncoding; [Console]::OutputEncoding = $script:Utf8 } catch { $eskiKonsol = $null }
    try {
        [IO.File]::WriteAllText($betik, $py, $script:Utf8)
        [IO.File]::WriteAllLines($liste, $Yollar, $script:Utf8)
        $yok = @(& $exe @pyArg $betik '--yoklama' 2>&1 | ForEach-Object { [string]$_ })
        if (-not ($yok -contains 'YAML_VAR')) { $sonuc.Neden = "Python var ama PyYAML yok ya da çalışmadı ($($yok -join ' '))"; return $sonuc }
        $cikti = @(& $exe @pyArg $betik $liste 2>&1 | ForEach-Object { [string]$_ })
        $bitti = $false
        foreach ($s in $cikti) {
            if ($s.StartsWith("HATA`t")) { [void]$sonuc.Hatalar.Add($s.Substring(5)) }
            if ($s.StartsWith("BITTI`t")) { $bitti = $true }
        }
        if (-not $bitti) { $sonuc.Neden = "Python denetimi tamamlanmadı: $($cikti -join ' | ')"; return $sonuc }
        $sonuc.Calisti = $true
    } finally {
        $ErrorActionPreference = $eskiEap
        $env:PYTHONIOENCODING = $eskiPy
        if ($null -ne $eskiKonsol) { try { [Console]::OutputEncoding = $eskiKonsol } catch { } }
        foreach ($f in @($betik, $liste)) { if ([IO.File]::Exists($f)) { [IO.File]::Delete($f) } }   # yalnızca kendi geçici dosyalarımız
    }
    return $sonuc
}

# ------------------------------------------------------------------ yedek
$script:KokAyarDosyalari = @('server.properties', 'bukkit.yml', 'spigot.yml', 'start.bat')

function Yedek-Al([string]$SunucuKok, [string]$YedekKok, $Plan, $PluginsListe) {
    Yaz 'ADIM' "Tam yedek alınıyor: $YedekKok"
    if ([IO.Directory]::Exists($YedekKok)) { throw "Yedek klasörü zaten var: $YedekKok" }
    [void][IO.Directory]::CreateDirectory($YedekKok)
    $plugins = [IO.Path]::Combine($SunucuKok, 'plugins')
    $yPlugins = [IO.Path]::Combine($YedekKok, 'plugins')
    $robo = $null
    if ($script:Windows) { $robo = Get-Command robocopy.exe -ErrorAction SilentlyContinue }
    if ($robo) {
        $cikti = & robocopy.exe $plugins $yPlugins /E /COPY:DAT /DCOPY:T /R:2 /W:2 /XJ /NP /NFL /NDL /NJH
        $kod = $LASTEXITCODE
        foreach ($s in @($cikti)) { if ([string]$s -ne '') { Yaz 'BILGI' "robocopy: $s" -SadeceGunluk } }
        if ($kod -ge 8) { throw "robocopy başarısız (çıkış kodu $kod)" }
    } else {
        foreach ($f in $PluginsListe) {
            $hedef = Yol-Birlestir $YedekKok (Goreli-Yol $SunucuKok $f.Yol)
            [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($hedef))
            [IO.File]::Copy($f.Yol, $hedef, $false)
            [IO.File]::SetLastWriteTimeUtc($hedef, [IO.File]::GetLastWriteTimeUtc($f.Yol))
        }
    }
    # kök ayar dosyaları ve config\*.yml
    $kokListe = New-Object System.Collections.Generic.List[string]
    foreach ($a in $script:KokAyarDosyalari) { $t = [IO.Path]::Combine($SunucuKok, $a); if ([IO.File]::Exists($t)) { [void]$kokListe.Add($t) } }
    $cfg = [IO.Path]::Combine($SunucuKok, 'config')
    if ([IO.Directory]::Exists($cfg)) { foreach ($t in [IO.Directory]::GetFiles($cfg, '*.yml')) { [void]$kokListe.Add($t) } }
    # plugins dışında kalan, üzerine yazılacak her hedef (ör. önceki çalıştırmadan kalan *.YENI)
    foreach ($o in $Plan) {
        if ($o.Durum -ne 'DEGISECEK') { continue }
        if ($o.HedefGoreli.StartsWith('plugins/')) { continue }
        $t = Yol-Birlestir $SunucuKok $o.HedefGoreli
        if (-not $kokListe.Contains($t)) { [void]$kokListe.Add($t) }
    }
    foreach ($t in $kokListe) {
        $hedef = Yol-Birlestir $YedekKok (Goreli-Yol $SunucuKok $t)
        [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($hedef))
        [IO.File]::Copy($t, $hedef, $false)
    }
    # --- doğrulama
    Yaz 'ADIM' 'Yedek doğrulanıyor (dosya sayısı, boyut, özet).'
    $eksik = 0
    foreach ($f in $PluginsListe) {
        $y = Yol-Birlestir $YedekKok (Goreli-Yol $SunucuKok $f.Yol)
        if (-not [IO.File]::Exists($y)) { $eksik++; Yaz 'HATA' "Yedekte yok: $y"; continue }
        if ((New-Object IO.FileInfo($y)).Length -ne $f.Boyut) { $eksik++; Yaz 'HATA' "Yedekte boyut farklı: $y" }
    }
    $ozet = 0
    foreach ($t in $kokListe) {
        $y = Yol-Birlestir $YedekKok (Goreli-Yol $SunucuKok $t)
        if (-not [IO.File]::Exists($y) -or (Sha256-Dosya $y) -ne (Sha256-Dosya $t)) { $eksik++; Yaz 'HATA' "Yedek özeti tutmuyor: $y" } else { $ozet++ }
    }
    foreach ($o in $Plan) {
        if ($o.Durum -ne 'DEGISECEK') { continue }
        $t = Yol-Birlestir $SunucuKok $o.HedefGoreli
        $y = Yol-Birlestir $YedekKok $o.HedefGoreli
        if (-not [IO.File]::Exists($y) -or (Sha256-Dosya $y) -ne (Sha256-Dosya $t)) { $eksik++; Yaz 'HATA' "Üzerine yazılacak dosyanın yedeği doğrulanamadı: $y" } else { $ozet++ }
    }
    if ($script:TestKip -eq 'YEDEK_BOZ') {
        # Yalnızca test: yedek doğrulamasının başarısızlığı yakaladığını göstermek için.
        $eksik++; Yaz 'HATA' 'TEST KİPİ: yedek doğrulaması bilerek başarısız sayıldı.'
    }
    if ($eksik -gt 0) { throw "Yedek doğrulanamadı ($eksik sorun). Kopyalamaya GEÇİLMEDİ." }
    Yaz 'TAMAM' "Yedek doğrulandı: plugins içinde $($PluginsListe.Count) dosya (sayı ve boyut), $ozet dosya SHA-256 ile; kök dosyaları: $($kokListe.Count)."
}

# ------------------------------------------------------------------ manifest ve geri alma
function Manifest-Ekle([string]$Manifest, [string]$Tur, [string]$Goreli, [string]$Sha) {
    [IO.File]::AppendAllText($Manifest, "$Tur`t$Goreli`t$Sha`r`n", $script:Utf8)
}

function Manifest-Oku([string]$Manifest) {
    $s = New-Object psobject -Property @{ Sunucu = ''; Kayitlar = (New-Object System.Collections.Generic.List[object]) }
    foreach ($l in [IO.File]::ReadAllLines($Manifest, $script:Utf8)) {
        if ($l.StartsWith("#sunucu`t")) { $s.Sunucu = $l.Substring(8); continue }
        if ($l.StartsWith('#') -or $l.Trim() -eq '') { continue }
        $h = $l.Split("`t")
        if ($h.Count -lt 2 -or @('ESKI', 'YENI') -notcontains $h[0]) { throw "Manifest satırı tanınmadı: $l" }
        $sha = ''
        if ($h.Count -ge 3) { $sha = $h[2] }
        [void]$s.Kayitlar.Add((New-Object psobject -Property @{ Tur = $h[0]; Goreli = $h[1]; Sha = $sha }))
    }
    return $s
}

# Manifestteki kayıtları ters sırayla geri alır. ESKI: yedekten geri kopyala. YENI: sil DEĞİL, yedek klasörüne taşı.
function Geri-Al-Uygula([string]$YedekKok, [string]$SunucuKok, [bool]$Gercek) {
    $manifest = [IO.Path]::Combine($YedekKok, 'manifest.tsv')
    $m = Manifest-Oku $manifest
    $kenara = [IO.Path]::Combine($YedekKok, "geri-alma-$($script:Zaman)-kaldirilanlar")
    $sorun = 0
    $islenen = @{}
    $dunyalar = Dunya-Klasorleri $SunucuKok
    for ($i = $m.Kayitlar.Count - 1; $i -ge 0; $i--) {
        $k = $m.Kayitlar[$i]
        if ($islenen.ContainsKey($k.Goreli)) { continue }
        $islenen[$k.Goreli] = $true
        try {
            $g = Normal-Goreli $k.Goreli
            $kor = Korunan-Yol $g $dunyalar
            if ($kor) { throw "korunan yol ($kor), dokunulmadı" }
            $hedef = Yol-Birlestir $SunucuKok $g
            if ($k.Tur -eq 'ESKI') {
                $y = Yol-Birlestir $YedekKok $g
                if (-not [IO.File]::Exists($y)) { throw "yedekte yok: $y" }
                if ($Gercek) {
                    [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($hedef))
                    [IO.File]::Copy($y, $hedef, $true)
                    if ((Sha256-Dosya $hedef) -ne (Sha256-Dosya $y)) { throw 'geri yükleme sonrası özet tutmuyor' }
                    Yaz 'BILGI' "geri yüklendi: $g" -SadeceGunluk
                } else { Yaz 'KURU' "geri yüklenecek (yedekten): $g" -SadeceGunluk }
            } else {
                if (-not [IO.File]::Exists($hedef)) { Yaz 'BILGI' "zaten yok: $g" -SadeceGunluk; continue }
                if ($Gercek) {
                    if ($k.Sha -and (Sha256-Dosya $hedef) -ne $k.Sha) { Yaz 'UYARI' "kurulumdan sonra değişmiş, yine de kenara alınıyor: $g" }
                    $yer = Yol-Birlestir $kenara $g
                    [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($yer))
                    [IO.File]::Move($hedef, $yer)
                    Yaz 'BILGI' "betiğin oluşturduğu dosya kenara alındı: $g -> $yer" -SadeceGunluk
                } else { Yaz 'KURU' "kenara alınacak (betiğin oluşturduğu dosya): $g" -SadeceGunluk }
            }
        } catch {
            $sorun++
            Yaz 'HATA' "Geri alınamadı: $($k.Goreli): $($_.Exception.Message)"
        }
    }
    Yaz 'BILGI' "Geri alma: $($islenen.Count) kayıt işlendi, $sorun sorun."
    return $sorun
}

# ------------------------------------------------------------------ uygula ve doğrula
function Kopyala-Uygula($Plan, [string]$SunucuKok, [string]$YedekKok, [string]$Manifest) {
    Yaz 'ADIM' 'Dosyalar kopyalanıyor.'
    $n = 0
    foreach ($o in $Plan) {
        if (@('YENI', 'DEGISECEK') -notcontains $o.Durum) { continue }
        $hedef = Yol-Birlestir $SunucuKok $o.HedefGoreli
        if ([IO.File]::Exists($hedef)) {
            $y = Yol-Birlestir $YedekKok $o.HedefGoreli
            if (-not [IO.File]::Exists($y)) { throw "Üzerine yazılacak dosyanın yedeği yok: $y" }
            Manifest-Ekle $Manifest 'ESKI' $o.HedefGoreli $o.SonSha
        } else {
            Manifest-Ekle $Manifest 'YENI' $o.HedefGoreli $o.SonSha
        }
        [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($hedef))
        [IO.File]::WriteAllBytes($hedef, $o.SonBayt)
        $o.Sonuc = 'yazıldı'
        $n++
        $ek = ''
        if ($o.Degistir) { $ek = " (DEGISTIR satırları canlı değerle: $(@($o.DegistirSatirlari | ForEach-Object { $_ + 1 }) -join ', '))" }
        Yaz 'BILGI' "$($o.Durum.ToLowerInvariant()): $($o.HedefGoreli)$ek" -SadeceGunluk
    }
    Yaz 'TAMAM' "$n dosya yazıldı."
}

function Kopya-Dogrula($Plan, [string]$SunucuKok, [string]$YedekKok) {
    Yaz 'ADIM' 'Kopyalama doğrulanıyor (SHA-256 / satır karşılaştırması, DEGISTIR taraması, YAML).'
    $sorun = New-Object System.Collections.Generic.List[string]
    $yamllar = New-Object System.Collections.Generic.List[string]
    foreach ($o in $Plan) {
        if ($o.Sonuc -ne 'yazıldı') { continue }
        $hedef = Yol-Birlestir $SunucuKok $o.HedefGoreli
        $hb = [IO.File]::ReadAllBytes($hedef)
        if (Yer-Tutucu-Var $hb) {
            # Kritik: gerçek şifre ezilmiş olabilir. Bu dosyayı hemen geri al.
            [void]$sorun.Add("DEGISTIR kaldı: $($o.HedefGoreli)")
            $y = Yol-Birlestir $YedekKok $o.HedefGoreli
            if ($o.Durum -eq 'DEGISECEK' -and [IO.File]::Exists($y)) { [IO.File]::Copy($y, $hedef, $true); Yaz 'HATA' "DEGISTIR bulundu, dosya yedekten geri yüklendi: $($o.HedefGoreli)" }
            else { Yaz 'HATA' "DEGISTIR bulundu (betiğin oluşturduğu dosya; genel geri almada kenara alınacak): $($o.HedefGoreli)" }
            $o.Sonuc = 'DEGISTIR-geri'
            continue
        }
        if ($o.Degistir) {
            $km = Metin-Oku $o.Kaynak
            $hm = Metin-Coz $hb
            $canli = Metin-Oku (Yol-Birlestir $YedekKok $o.CanliGoreli)
            if ($null -eq $canli) { $canli = Metin-Oku (Yol-Birlestir $SunucuKok $o.CanliGoreli) }
            $ks = $km.Metin.Split([char]10); $hs = $hm.Metin.Split([char]10)
            if ($ks.Length -ne $hs.Length -or $km.Bom -ne $hm.Bom) { [void]$sorun.Add("satır sayısı/BOM farklı: $($o.HedefGoreli)"); continue }
            $cs = @{}
            foreach ($c in $canli.Metin.Split([char]10)) { $cs[$c.TrimEnd("`r")] = $true }
            for ($i = 0; $i -lt $ks.Length; $i++) {
                if ($o.DegistirSatirlari -contains $i) {
                    $hsat = $hs[$i].TrimEnd("`r")
                    if (-not $cs.ContainsKey($hsat) -or $hsat.Contains($script:YerTutucu)) { [void]$sorun.Add("satır $($i + 1) canlı değerle eşleşmiyor: $($o.HedefGoreli)") }
                } elseif ($ks[$i] -cne $hs[$i]) { [void]$sorun.Add("satır $($i + 1) kaynaktan farklı: $($o.HedefGoreli)") }
            }
        } else {
            if ((Sha256-Bayt $hb) -ne (Sha256-Dosya $o.Kaynak)) { [void]$sorun.Add("SHA-256 kaynakla eşleşmiyor: $($o.HedefGoreli)") }
        }
        if ($o.HedefGoreli -match '\.ya?ml$') { [void]$yamllar.Add($hedef) }
    }
    $yd = Yaml-Denetle $yamllar.ToArray()
    if ($yd.Calisti) {
        foreach ($h in $yd.Hatalar) { [void]$sorun.Add("YAML söz dizimi: $h") }
        Yaz 'BILGI' "YAML denetimi: $($yamllar.Count) dosya, $($yd.Hatalar.Count) hata."
    } else {
        Yaz 'UYARI' "YAML söz dizimi denetimi ATLANDI: $($yd.Neden)"
        $script:YamlAtlandi = $yd.Neden
    }
    foreach ($s in $sorun) { Yaz 'HATA' "Doğrulama: $s" }
    if ($sorun.Count -eq 0) { Yaz 'TAMAM' 'Kopyalama doğrulandı.' }
    return $sorun.Count
}

# ------------------------------------------------------------------ raporlar
function Plan-Yazdir($Plan) {
    $etiket = @{ YENI = 'oluşturulacak'; DEGISECEK = 'üzerine yazılacak'; AYNI = 'zaten aynı, atlanacak'; ATLA = 'ATLANACAK (elle birleştir)'; HATA = 'HATA' }
    foreach ($o in $Plan) {
        $ek = ''
        if ($o.Islem -eq 'YAN') { $ek = " [yanına: $($o.Neden); canlı: $($o.CanliGoreli)]" }
        if ($o.Degistir) { $ek += ' [DEGISTIR: canlı değer korunacak]' }
        if ($o.Not) { $ek += " [$($o.Not)]" }
        $ekranda = ($o.Islem -eq 'YAN' -or $o.Degistir -or $o.Not -or $o.Durum -eq 'ATLA' -or $o.Durum -eq 'HATA')
        $sev = 'BILGI'
        if ($o.Durum -eq 'ATLA') { $sev = 'UYARI' }
        if ($o.Durum -eq 'HATA') { $sev = 'HATA' }
        Yaz $sev ("satır {0,3} | {1,-17} | {2}{3}" -f $o.Satir, $o.Tur, $o.HedefGoreli, $ek) -SadeceGunluk:(-not $ekranda)
        if (-not $ekranda) { continue }
    }
    $g = @($Plan | Group-Object Durum | ForEach-Object { "$($etiket[$_.Name]): $($_.Count)" })
    Yaz 'BILGI' ("Plan özeti ({0} dosya): {1}" -f $Plan.Count, ($g -join ' · '))
}

function Fark-Raporu($Satirlar, $Plan, $PaketKok, $Gorulen, [bool]$Gercek) {
    Yaz 'ADIM' 'FARK RAPORU: kurulum tablosu <-> gerçekten yapılan'
    foreach ($s in $Satirlar) {
        $p = @($Plan | Where-Object { $_.Satir -eq $s.No })
        if ($s.Tur -eq 'konsol') { Yaz 'BILGI' ("satır {0,3} | konsol      | {1}: kopyalanmaz, konsola elle" -f $s.No, $s.Desen) -SadeceGunluk; continue }
        $yaz = @($p | Where-Object { $_.Sonuc -eq 'yazıldı' }).Count
        $ayni = @($p | Where-Object { $_.Durum -eq 'AYNI' }).Count
        $atla = @($p | Where-Object { $_.Durum -eq 'ATLA' }).Count
        $diger = $p.Count - $yaz - $ayni - $atla
        $metin = "satır {0,3} | {1,-11} | adet {2,3} | yazılan {3,3} | aynı {4,3} | atlanan {5,2}" -f $s.No, $s.Tur, $s.Adet, $yaz, $ayni, $atla
        if (-not $Gercek) { $metin = "satır {0,3} | {1,-11} | adet {2,3} | planlanan {3,3} | aynı {4,3} | atlanacak {5,2}" -f $s.No, $s.Tur, $s.Adet, @($p | Where-Object { @('YENI', 'DEGISECEK') -contains $_.Durum }).Count, $ayni, $atla; $diger = 0 }
        $sev = 'BILGI'
        if ($atla -gt 0 -or $diger -gt 0 -or ($s.Adet -match '^\d+$' -and [int]$s.Adet -ne $p.Count)) { $sev = 'UYARI' }
        Yaz $sev "$metin | $($s.Desen)" -SadeceGunluk:($sev -eq 'BILGI')
    }
    $tum = Paket-Dosyalari $PaketKok
    $disari = @($tum | Where-Object { -not $Gorulen.ContainsKey($_) })
    foreach ($f in $disari) { Yaz 'UYARI' "Pakette var, tabloda yok (KOPYALANMADI): $f" }
    $top = @($Plan | Where-Object { $_.Sonuc -eq 'yazıldı' }).Count
    Yaz 'BILGI' ("Tablo: {0} satır, {1} dosya · yazılan {2} · aynı {3} · atlanan {4} · tablo dışı paket dosyası {5}" -f $Satirlar.Count, $Plan.Count, $top,
        @($Plan | Where-Object { $_.Durum -eq 'AYNI' }).Count, @($Plan | Where-Object { $_.Durum -eq 'ATLA' }).Count, $disari.Count)
}

function Elle-Yapilacaklar($Plan, $Konsol, [string]$PaketKok, [string]$SunucuKok, [bool]$Gercek) {
    $E = { param($m) Yaz 'ELLE' $m }
    $yer = 'yazılacak'
    if ($Gercek) { $yer = 'yazıldı' }
    & $E ''
    & $E '==================== ELLE YAPILACAKLAR (00_KURULUM.md sırasıyla) ===================='
    & $E 'Betik sunucuyu BAŞLATMADI ve başlatmaz. Aşağıdakileri sırayla yapın.'
    $no = 1
    $yamalar = @($Plan | Where-Object { $_.Tur -eq 'yama' -and $_.Durum -ne 'ATLA' -and $_.KaynakGoreli -like '*.YAMA*' })
    & $E "$no) YAMA birleştirmeleri (§3.2, sunucu KAPALIYKEN). Betik bunları BİRLEŞTİRMEDİ; yalnızca hedefin yanına $($yer):"
    foreach ($o in $yamalar) {
        $ek = ''
        if ($o.CanliGoreli -like '*Multiverse-Core*') { $ek = '   <-- ŞİMDİ UYGULAMAYIN: LuckPerms izinlerinden SONRA (aşağıda)' }
        if ($o.CanliGoreli -like '*ViaVersion*') { $ek = '   <-- iki ViaVersion yamasından YALNIZCA BİRİ' }
        & $E ("     {0}  ->  {1}{2}" -f (Yol-Birlestir $SunucuKok $o.HedefGoreli), $o.CanliGoreli, $ek)
    }
    $no++
    $yeniler = @($Plan | Where-Object { $_.Islem -eq 'YAN' -and $_.KaynakGoreli -notlike '*.YAMA*' -and $_.Durum -ne 'ATLA' })
    & $E "$no) Sunucu kökü dosyaları: üzerine YAZILMADI, <ad>.YENI olarak yanına $yer. Canlı dosyayla karşılaştırıp elle aktarın:"
    foreach ($o in $yeniler) {
        $ek = ''
        if ($o.CanliGoreli -eq 'server.properties') { $ek = '   (kendi management-server-secret değerinizi koruyun; .YENI içine canlı değer yazıldı)' }
        if ($o.CanliGoreli -like '*paper-world-defaults*') { $ek = '   (iki paper-world-defaults dosyasından YALNIZCA BİRİ; ANTIXRAY, Orebfuscator ile birlikte kullanılmaz)' }
        if ($o.CanliGoreli -eq 'start.bat') { $ek = '   (spigot.yml restart-script: start.bat ile birlikte)' }
        & $E ("     {0}  ->  {1}{2}" -f (Yol-Birlestir $SunucuKok $o.HedefGoreli), $o.CanliGoreli, $ek)
    }
    $atla = @($Plan | Where-Object { $_.Durum -eq 'ATLA' -or $_.Durum -eq 'HATA' })
    if ($atla.Count -gt 0) {
        $no++
        & $E "$no) ELLE BİRLEŞTİR: kaynakta DEGISTIR yer tutucusu var ve canlı değer güvenle eşleştirilemedi; dosya KOPYALANMADI (gerçek şifreniz ezilmesin diye):"
        foreach ($o in $atla) { & $E ("     {0}  ->  {1}   ({2})" -f $o.Kaynak, $o.HedefGoreli, $o.Not) }
        & $E '     Paket dosyasındaki değişiklikleri canlı dosyaya elle aktarın; şifre/secret satırlarına dokunmayın.'
    }
    if ($script:DurdurTxt) { $no++; & $E "$no) durdur.txt betik tarafından oluşturuldu ($($script:DurdurTxt)): sunucuyu açmadan önce silin, yoksa start.bat çökmede yeniden başlatmaz." }
    $no++
    & $E "$no) Sunucuyu whitelist açık olarak başlatın (server.properties: white-list=true ya da açılır açılmaz 'whitelist on'); logu denetleyin: duman testi 1-5 (§7)."
    & $E "     Kurulumdan önce 'lp export hs-oncesi' ve 'lp group default permission info' kaydetmediyseniz ŞİMDİ, LuckPerms komutlarından ÖNCE kaydedin (§0.2)."
    $no++
    & $E "$no) PlaceholderAPI genişletmeleri (§1, sunucu açık): papi ecloud download Player · Vault · Statistic · Math · LuckPerms, sonra papi reload."
    $no++
    $lp = @($Konsol | Where-Object { $_.Kaynak -like 'kurulum/*' } | ForEach-Object { $_.Tam })
    $portal = @($Konsol | Where-Object { $_.Kaynak -notlike 'kurulum/*' } | ForEach-Object { $_.Tam })
    $mv = @($Plan | Where-Object { $_.CanliGoreli -like '*Multiverse-Core/config.yml' } | ForEach-Object { Yol-Birlestir $SunucuKok $_.HedefGoreli })
    & $E "$no) LuckPerms ve portal kilidi (§4) — SIRA ÖNEMLİ:"
    & $E "     a) Önce kontrol: 'lp group default permission info' (pa.limit.*, pa.purchase, pa.bid, essentials.eco.loan, playerwarps.settings.setadmission olmamalı); 'lp search essentials.eco.loan'."
    & $E "     b) ÖNCE çağ grupları: $($lp -join ', ')"
    & $E "        satırlarını sırayla konsola yapıştırın ('#' ile başlayanları atlayın). Dosya sonundaki yorumlu 'bulkupdate' satırı YASAK: asla açmayın, asla çalıştırmayın."
    & $E "     c) lp sync; doğrulama: lp track cag info · lp group cag-3 info."
    & $E "     d) ÖNCE portal izinleri (multiverse.access.*): $($portal -join ', ')"
    & $E "        OP olmayan yetkili gruplarına: lp group <grup> permission set multiverse.access.* true"
    & $E "     e) EN SON Multiverse enforce-access: $($mv -join ', ') -> Multiverse-Core/config.yml (world.enforce-access: true), sonra /mv reload."
    & $E "        Bunu izinlerden ÖNCE yaparsanız OP olmayan herkes world ve lobby dahil hiçbir dünyaya giremez."
    $no++
    & $E "$no) Dünya ayarları (§5): difficulty hard, keepInventory false, doInsomnia true, playersSleepingPercentage 50."
    $no++
    & $E "$no) Mevcut oyuncuların geçişi (§8, docs/GECIS.md) KAPSAM DIŞI: betik oyuncu verisine (playerdata, userdata, *.db, LuckPerms verisi, bakiyeler) HİÇ dokunmadı. Kararı siz uygulayın."
    $no++
    & $E "$no) Yeniden yükleme sırası (§6; yalnızca sunucu açıkken dosya değiştirirseniz): lp sync -> mm reload -> shop reload -> jobs reload -> ce reload -> dm reload."
    & $E "     ExcellentEconomy yeni 'parca' birimi (ve UltimateClaims) için sunucuyu bir kez TAM YENİDEN BAŞLATIN; reload yetmez."
    $no++
    & $E "$no) Duman testi (§7, 60 adım, ~2 saat): $([IO.Path]::Combine($PaketKok, '00_KURULUM.md')) §7; en sonda whitelist off."
    & $E '======================================================================================'
}

function Paket-Kok-Bul([string]$Yol) {
    $taban = $Yol
    if ($taban -eq '') { $taban = Split-Path -Parent $PSScriptRoot }
    $taban = Temiz-Yol $taban
    foreach ($a in @($taban, (Yol-Birlestir $taban 'sunucu/plugins/_HardSurvival-Paket'), (Yol-Birlestir $taban 'plugins/_HardSurvival-Paket'))) {
        if ([IO.File]::Exists([IO.Path]::Combine($a, '00_KURULUM.md'))) { return $a }
    }
    return $null
}

# ------------------------------------------------------------------ ana akış: kurulum
function Kurulum-Ana {
    $gercek = [bool]$Uygula
    $kip = 'KURU ÇALIŞTIRMA (hiçbir sunucu dosyası değişmez; uygulamak için -Uygula)'
    if ($gercek) { $kip = 'UYGULA' }
    Yaz 'ADIM' "Hard Survival kurulum betiği · kip: $kip"
    $SunucuKok = Temiz-Yol $SunucuYolu
    if ($SunucuKok -eq '' -or -not [IO.Directory]::Exists($SunucuKok)) {
        Yaz 'HATA' "Sunucu yolu bulunamadı: '$SunucuYolu'. Betiğin başındaki AYARLAR bölümünde `$SunucuYolu değerini düzeltin."
        $script:Cikis = 2; return
    }
    $PaketKok = Paket-Kok-Bul $PaketYolu
    if ($null -eq $PaketKok) {
        Yaz 'HATA' "Paket bulunamadı (00_KURULUM.md yok): '$PaketYolu'. `$PaketYolu deponun klonunu ya da _HardSurvival-Paket klasörünü göstermeli."
        $script:Cikis = 2; return
    }
    $yedekler = [IO.Path]::Combine($SunucuKok, '_duzenleme-yedekleri')
    if ($gercek) { Gunluk-Baslat ([IO.Path]::Combine($yedekler, "kurulum-$($script:Zaman).log")) }
    else { Gunluk-Baslat ([IO.Path]::Combine([IO.Path]::GetTempPath(), "hs-kurulum-KURU-$($script:Zaman).log")) }
    Yaz 'BILGI' "Sunucu: $SunucuKok"
    Yaz 'BILGI' "Paket : $PaketKok"
    Yaz 'BILGI' "Günlük: $($script:GunlukYolu)"

    $onkosul = New-Object System.Collections.Generic.List[string]
    # --- güvenlik ön koşulları (dosya)
    $plugins = [IO.Path]::Combine($SunucuKok, 'plugins')
    if (-not [IO.Directory]::Exists($plugins)) { [void]$onkosul.Add("plugins klasörü yok: $plugins") }
    if (-not [IO.File]::Exists([IO.Path]::Combine($SunucuKok, 'server.properties'))) { [void]$onkosul.Add("server.properties yok: $SunucuKok") }
    if ($PaketKok.StartsWith($SunucuKok + $script:Sep) -and -not $PaketKok.StartsWith($plugins + $script:Sep)) { [void]$onkosul.Add('Paket, sunucu klasörünün içinde ama plugins dışında; beklenmeyen yerleşim.') }
    $fawe = @()
    $we = @()
    if ([IO.Directory]::Exists($plugins)) {
        $jarlar = @([IO.Directory]::GetFiles($plugins, '*.jar') | ForEach-Object { [IO.Path]::GetFileName($_) })
        $fawe = @($jarlar | Where-Object { $_ -like 'FastAsyncWorldEdit*.jar' })
        $we = @($jarlar | Where-Object { $_ -like '*worldedit*.jar' -and $_ -notlike '*FastAsyncWorldEdit*' })
        if ($fawe.Count -eq 0) { [void]$onkosul.Add('FAWE jar dosyası plugins içinde yok (FastAsyncWorldEdit*.jar; 00_KURULUM §0.1, S3).') }
        else { Yaz 'BILGI' "FAWE: $($fawe -join ', ')" }
        if ($we.Count -gt 0) { [void]$onkosul.Add("Ayrı WorldEdit jar'ı var, FAWE ile çakışır (§0.1, S3): $($we -join ', ')") }
        if ([IO.File]::Exists([IO.Path]::Combine($plugins, 'ExcellentEconomy/currencies/money.yml'))) { Yaz 'UYARI' 'ExcellentEconomy/currencies/money.yml var: §0.1 ve §2 (S2) — oluşturulmamalı. Betik bu dosyaya dokunmaz.' }
    }
    if ($onkosul.Count -gt 0) {
        foreach ($s in $onkosul) { Yaz 'HATA' "Ön koşul: $s" }
        Yaz 'HATA' 'Ön koşullar sağlanmadı; hiçbir dosya değiştirilmedi.'
        $script:Cikis = 2; return
    }

    # --- tablo ve plan
    Yaz 'ADIM' 'Kopyalama tablosu ayrıştırılıyor (00_KURULUM.md §3.1).'
    $kurulumMd = [IO.Path]::Combine($PaketKok, '00_KURULUM.md')
    $satirlar = Tablo-Oku $kurulumMd
    if ($satirlar.Count -eq 0) { Yaz 'HATA' 'Tabloda hiç satır bulunamadı.'; $script:Cikis = 2; return }
    $dunyalar = Dunya-Klasorleri $SunucuKok
    if ($dunyalar.Count -gt 0) { Yaz 'BILGI' "Dünya klasörleri (dokunulmaz): $($dunyalar -join ', ')" }
    $p = Plan-Olustur $satirlar $PaketKok $SunucuKok $dunyalar
    Yaz 'BILGI' "Tablo: $($satirlar.Count) satır, $($p.Plan.Count) kopyalanacak/yanına konacak dosya, $($p.Konsol.Count) konsol dosyası."
    foreach ($h in $p.Hatalar) { [void]$onkosul.Add("tablo: $h") }
    Durum-Hesapla $p.Plan $SunucuKok
    foreach ($o in @($p.Plan | Where-Object { $_.Durum -eq 'HATA' })) { [void]$onkosul.Add("$($o.HedefGoreli): $($o.Not)") }
    Plan-Yazdir $p.Plan

    # --- kaynak YAML denetimi (kopyalamadan önce)
    $kaynakYaml = @($p.Plan | Where-Object { $_.KaynakGoreli -match '\.ya?ml$' } | ForEach-Object { $_.Kaynak })
    $yd = Yaml-Denetle $kaynakYaml
    if ($yd.Calisti) {
        Yaz 'BILGI' "Paket YAML denetimi: $($kaynakYaml.Count) dosya, $($yd.Hatalar.Count) hata."
        foreach ($h in $yd.Hatalar) { [void]$onkosul.Add("paket YAML hatası: $h") }
    } else { Yaz 'UYARI' "YAML söz dizimi denetimi yapılamayacak: $($yd.Neden)"; $script:YamlAtlandi = $yd.Neden }

    # --- disk
    $pluginsListe = Dosya-Listele $plugins
    $gerek = [long]0
    foreach ($f in $pluginsListe) { $gerek += $f.Boyut }
    foreach ($o in $p.Plan) { if (@('YENI', 'DEGISECEK') -contains $o.Durum) { $gerek += $o.SonBayt.Length } }
    $gerek += [long]$EkBosAlanMB * 1MB
    try {
        $surucu = New-Object IO.DriveInfo([IO.Path]::GetPathRoot($SunucuKok))
        $bos = $surucu.AvailableFreeSpace
        Yaz 'BILGI' ("Disk: boş {0:N0} MB, gereken {1:N0} MB (yedek + kopya + {2} MB pay)." -f ($bos / 1MB), ($gerek / 1MB), $EkBosAlanMB)
        if ($bos -lt $gerek) { [void]$onkosul.Add(("Boş disk yetersiz: {0:N0} MB var, {1:N0} MB gerekiyor." -f ($bos / 1MB), ($gerek / 1MB))) }
    } catch { [void]$onkosul.Add("Boş disk alanı ölçülemedi: $($_.Exception.Message)") }

    # --- Paper süreci
    $surecler = Paper-Surecleri
    $kilitli = @()
    $adaylar = @()
    foreach ($f in $fawe) { $adaylar += [IO.Path]::Combine($plugins, $f) }
    $adaylar += @([IO.Directory]::GetFiles($SunucuKok, '*.jar') | Where-Object { [IO.Path]::GetFileName($_) -match $PaperJarDeseni })
    foreach ($j in $adaylar) { if (Dosya-Kilitli $j) { $kilitli += $j } }
    if ($surecler.Count -gt 0) { foreach ($s in $surecler) { Yaz 'UYARI' "Çalışan Paper süreci: $($s.Id) $($s.Ad) · $($s.Komut)" } }
    if ($kilitli.Count -gt 0 -and $surecler.Count -eq 0) { [void]$onkosul.Add("Jar dosyası başka bir süreç tarafından kilitli (sunucu çalışıyor olabilir): $($kilitli -join ', ')") }

    if ($onkosul.Count -gt 0) {
        foreach ($s in $onkosul) { Yaz 'HATA' "Ön koşul: $s" }
        Yaz 'HATA' 'Ön koşullar sağlanmadı; hiçbir dosya değiştirilmedi.'
        Elle-Yapilacaklar $p.Plan $p.Konsol $PaketKok $SunucuKok $false
        $script:Cikis = 2; return
    }
    if ($surecler.Count -gt 0) {
        if (-not $SunucuyuDurdur) {
            Yaz 'HATA' 'Paper çalışıyor. Kopyalama sunucu KAPALIYKEN yapılır: konsolda stop yazın ya da betiği -SunucuyuDurdur ile çalıştırın.'
            Elle-Yapilacaklar $p.Plan $p.Konsol $PaketKok $SunucuKok $false
            $script:Cikis = 2; return
        }
        if (-not $gercek) { Yaz 'KURU' "-Uygula ile çalışsaydı Paper ($($surecler.Count) süreç) Ctrl+C ile zarifçe durdurulacak, en çok $DurdurmaBeklemeSn sn beklenecekti." }
        else {
            if (-not (Sunucuyu-Durdur $surecler $SunucuKok)) { Yaz 'HATA' 'Sunucu durdurulamadı; hiçbir paket dosyası kopyalanmadı.'; $script:Cikis = 2; return }
            $tekrar = Paper-Surecleri
            if ($tekrar.Count -gt 0) { Yaz 'HATA' 'Durdurmadan sonra hâlâ Paper süreci var; kopyalanmadı.'; $script:Cikis = 2; return }
        }
    } else { Yaz 'TAMAM' 'Paper süreci çalışmıyor.' }

    if (-not $gercek) {
        Fark-Raporu $satirlar $p.Plan $PaketKok $p.Gorulen $false
        Elle-Yapilacaklar $p.Plan $p.Konsol $PaketKok $SunucuKok $false
        Yaz 'KURU' "KURU ÇALIŞTIRMA bitti: hiçbir sunucu dosyası değişmedi. Uygulamak için aynı komutu -Uygula ile çalıştırın. Ayrıntı: $($script:GunlukYolu)"
        $script:Cikis = 0; return
    }

    # --- yedek
    $yedekKok = [IO.Path]::Combine($yedekler, "hs-oncesi-$($script:Zaman)")
    try {
        Yedek-Al $SunucuKok $yedekKok $p.Plan $pluginsListe
    } catch {
        Yaz 'HATA' "Yedek: $($_.Exception.Message)"
        Yaz 'HATA' "Kopyalamaya geçilmedi; hiçbir sunucu dosyası değişmedi. (Yarım yedek klasörü incelemeniz için bırakıldı: $yedekKok)"
        $script:Cikis = 2; return
    }
    $manifest = [IO.Path]::Combine($yedekKok, 'manifest.tsv')
    [IO.File]::WriteAllText($manifest, "#HS-KURULUM-MANIFEST v1`r`n#sunucu`t$SunucuKok`r`n#zaman`t$($script:Zaman)`r`n#paket`t$PaketKok`r`n", $script:Utf8)
    if ($script:DurdurTxt) { Manifest-Ekle $manifest 'YENI' (Goreli-Yol $SunucuKok $script:DurdurTxt) (Sha256-Dosya $script:DurdurTxt) }
    try {
        [IO.File]::Copy($PSCommandPath, [IO.Path]::Combine($yedekKok, 'kurulum.ps1'), $true)
        $ga = [IO.Path]::Combine($PSScriptRoot, 'geri_al.bat')
        if ([IO.File]::Exists($ga)) { [IO.File]::Copy($ga, [IO.Path]::Combine($yedekKok, 'geri_al.bat'), $true) }
        else { Yaz 'UYARI' "geri_al.bat betiğin yanında yok; geri alma: powershell -File `"$yedekKok\kurulum.ps1`" -GeriAl -YedekKlasoru `"$yedekKok`"" }
    } catch { Yaz 'UYARI' "Geri alma araçları yedeğe kopyalanamadı: $($_.Exception.Message)" }

    # --- kopyala + doğrula; hata olursa geri al
    $hata = $null
    try {
        Kopyala-Uygula $p.Plan $SunucuKok $yedekKok $manifest
        $sorun = Kopya-Dogrula $p.Plan $SunucuKok $yedekKok
        if ($sorun -gt 0) { $hata = "doğrulamada $sorun sorun" }
    } catch {
        $hata = $_.Exception.Message
    }
    if ($hata) {
        Yaz 'HATA' "Kopyalama/doğrulama başarısız: $hata"
        Yaz 'ADIM' 'Otomatik geri alma: yapılan değişiklikler yedekten geri yükleniyor.'
        $gs = Geri-Al-Uygula $yedekKok $SunucuKok $true
        if ($gs -eq 0) { Yaz 'TAMAM' 'Otomatik geri alma tamamlandı; sunucu dosyaları kurulum öncesi hâlinde.'; $script:Cikis = 1 }
        else { Yaz 'HATA' "Otomatik geri alma $gs dosyada başarısız! Tam yedek: $yedekKok (plugins klasörünü elle geri kopyalayabilirsiniz)."; $script:Cikis = 3 }
        return
    }
    $script:KopyaBitti = $true
    Fark-Raporu $satirlar $p.Plan $PaketKok $p.Gorulen $true
    $atlanan = @($p.Plan | Where-Object { $_.Durum -eq 'ATLA' }).Count
    if ($atlanan -gt 0) { Yaz 'UYARI' "$atlanan dosya DEGISTIR koruması nedeniyle KOPYALANMADI; ELLE YAPILACAKLAR listesindeki 'ELLE BİRLEŞTİR' maddesine bakın." }
    Yaz 'BILGI' "Yedek ve manifest: $yedekKok  ·  geri alma: $([IO.Path]::Combine($yedekKok, 'geri_al.bat'))"
    if ($script:YamlAtlandi) { Yaz 'UYARI' "YAML denetimi yapılamadı ($($script:YamlAtlandi)); duman testi 1. adımda python3 araclar/yaml_denetimi.py önerilir." }
    Elle-Yapilacaklar $p.Plan $p.Konsol $PaketKok $SunucuKok $true
    Yaz 'TAMAM' "Kurulum betiği bitti. Günlük: $($script:GunlukYolu)"
    $script:Cikis = 0
}

# ------------------------------------------------------------------ ana akış: geri alma
function GeriAl-Ana {
    $gercek = [bool]$Uygula
    $yk = Temiz-Yol $YedekKlasoru
    $manifest = ''
    if ($yk -ne '') { $manifest = [IO.Path]::Combine($yk, 'manifest.tsv') }
    if ($yk -eq '' -or -not [IO.File]::Exists($manifest)) { Yaz 'HATA' "Yedek klasörü ya da manifest.tsv bulunamadı: '$YedekKlasoru'"; $script:Cikis = 2; return }
    $m = Manifest-Oku $manifest
    $sk = $m.Sunucu
    if ($script:BagliParametreler.ContainsKey('SunucuYolu') -or $sk -eq '') { $sk = Temiz-Yol $SunucuYolu }
    if (-not [IO.Directory]::Exists($sk)) { Yaz 'HATA' "Sunucu klasörü yok: $sk"; $script:Cikis = 2; return }
    if ($gercek) { Gunluk-Baslat ([IO.Path]::Combine($sk, "_duzenleme-yedekleri/geri-alma-$($script:Zaman).log")) }
    else { Gunluk-Baslat ([IO.Path]::Combine([IO.Path]::GetTempPath(), "hs-geri-alma-KURU-$($script:Zaman).log")) }
    $kip = 'KURU (yalnızca listeler; uygulamak için -Uygula)'
    if ($gercek) { $kip = 'UYGULA' }
    Yaz 'ADIM' "Geri alma · kip: $kip · yedek: $yk · sunucu: $sk · günlük: $($script:GunlukYolu)"
    $sur = Paper-Surecleri
    if ($sur.Count -gt 0) {
        if (-not ($SunucuyuDurdur -and $gercek)) { Yaz 'HATA' 'Paper çalışıyor; geri alma sunucu KAPALIYKEN yapılır (stop ya da -SunucuyuDurdur).'; $script:Cikis = 2; return }
        if (-not (Sunucuyu-Durdur $sur $sk)) { $script:Cikis = 2; return }
    }
    $eski = @($m.Kayitlar | Where-Object { $_.Tur -eq 'ESKI' }).Count
    $yeni = @($m.Kayitlar | Where-Object { $_.Tur -eq 'YENI' }).Count
    Yaz 'BILGI' "Manifest: $eski dosya yedekten geri yüklenecek, betiğin oluşturduğu $yeni dosya yedek klasörüne taşınacak (silinmez)."
    foreach ($k in $m.Kayitlar) { Yaz 'BILGI' "  $($k.Tur)  $($k.Goreli)" }
    $s = Geri-Al-Uygula $yk $sk $gercek
    if ($s -gt 0) { $script:Cikis = 3; return }
    if ($gercek) {
        Yaz 'TAMAM' 'Geri alma tamamlandı. Oyuncu verisine dokunulmadı. LuckPerms grupları kurulduysa 00_KURULUM.md §9.4, enforce-access için §9.3.'
        Yaz 'BILGI' 'Not: betiğin oluşturduğu boş klasörler (ör. DeluxeMenus/gui_menus/hardsurvival) yerinde kalır; zararsızdır.'
    } else { Yaz 'KURU' 'KURU geri alma: hiçbir dosya değişmedi. Uygulamak için -Uygula ekleyin.' }
    $script:Cikis = 0
}

# ------------------------------------------------------------------ giriş
$script:DurdurTxt = $null
$script:YamlAtlandi = $null
$script:KopyaBitti = $false
$script:BagliParametreler = $PSBoundParameters
try {
    if ($GeriAl) { GeriAl-Ana } else { Kurulum-Ana }
} catch {
    Yaz 'HATA' "Beklenmeyen hata: $($_.Exception.Message)"
    Yaz 'HATA' ("Konum: " + $_.InvocationInfo.PositionMessage) -SadeceGunluk
    if ($script:KopyaBitti) {
        Yaz 'HATA' 'Dosyalar kopyalanmış ve doğrulanmıştı; hata rapor aşamasında. Kurulum yerinde; günlüğü inceleyin (geri almak için yedekteki geri_al.bat).'
        $script:Cikis = 1
    } elseif ($script:Cikis -eq 0) { $script:Cikis = 2 }
}
if (-not $script:GunlukYolu) {
    try { Gunluk-Baslat ([IO.Path]::Combine([IO.Path]::GetTempPath(), "hs-kurulum-$($script:Zaman).log")); Write-Host "Günlük: $($script:GunlukYolu)" } catch { }
}
exit $script:Cikis
