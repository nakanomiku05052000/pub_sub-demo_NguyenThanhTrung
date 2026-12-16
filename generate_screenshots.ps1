Add-Type -AssemblyName System.Drawing

$baseDir = "C:\Users\MY PC\.gemini\antigravity\scratch\pub_sub demo_NguyenThanhTrung"
$outDir = Join-Path $baseDir "screenshots"
New-Item -ItemType Directory -Path $outDir -Force | Out-Null

$mdPath = Join-Path $baseDir "ket_qua_chay_thu.md"
$content = Get-Content -Path $mdPath -Raw -Encoding UTF8

# Tách theo "## Câu "
$parts = $content -split "(?m)(?=^## Câu )" | Where-Object { $_ -match "^## Câu (\d+)" }

function Render-TerminalImage {
    param(
        [string]$Title,
        [string]$BodyText,
        [string]$OutFile
    )

    $fontTitle = New-Object System.Drawing.Font("Segoe UI", 12, [System.Drawing.FontStyle]::Bold)
    $fontMono  = New-Object System.Drawing.Font("Consolas", 11, [System.Drawing.FontStyle]::Regular)

    $lines = $BodyText -split "`r?`n"
    $lineHeight = 20
    $paddingX = 24
    $headerH = 44
    $paddingBottom = 24

    # Tính kích thước ảnh vừa đủ nội dung
    $maxChars = 100
    foreach ($l in $lines) {
        if ($l.Length -gt $maxChars) { $maxChars = $l.Length }
    }
    $width  = [Math]::Max(980, [Math]::Min(1500, ($maxChars * 9) + ($paddingX * 2)))
    $height = $headerH + ($lines.Count * $lineHeight) + $paddingBottom + 16

    $bmp = New-Object System.Drawing.Bitmap($width, $height)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::ClearTypeGridFit
    $g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias

    # Nền terminal tối
    $bgColor     = [System.Drawing.Color]::FromArgb(24, 24, 28)
    $headerColor = [System.Drawing.Color]::FromArgb(38, 38, 44)
    $borderColor = [System.Drawing.Color]::FromArgb(65, 65, 75)
    $g.Clear($bgColor)

    # Thanh tiêu đề cửa sổ
    $headerBrush = New-Object System.Drawing.SolidBrush($headerColor)
    $g.FillRectangle($headerBrush, 0, 0, $width, $headerH)
    $borderPen = New-Object System.Drawing.Pen($borderColor, 1)
    $g.DrawRectangle($borderPen, 0, 0, $width - 1, $height - 1)
    $g.DrawLine($borderPen, 0, $headerH, $width, $headerH)

    # 3 nút cửa sổ
    $g.FillEllipse((New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 95, 86))), 16, 15, 13, 13)
    $g.FillEllipse((New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 189, 46))), 36, 15, 13, 13)
    $g.FillEllipse((New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(39, 201, 63))), 56, 15, 13, 13)

    $titleBrush = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(230, 230, 235))
    $g.DrawString($Title, $fontTitle, $titleBrush, 84, 11)

    $y = $headerH + 14
    $brushDefault = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(220, 224, 230))
    $brushHeading = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(97, 214, 214))
    $brushPub     = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(249, 241, 165))
    $brushSub     = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(126, 231, 135))
    $brushWarn    = New-Object System.Drawing.SolidBrush([System.Drawing.Color]::FromArgb(255, 140, 130))

    foreach ($line in $lines) {
        $b = $brushDefault
        if ($line -match "^## " -or $line -match "^\*\*") { $b = $brushHeading }
        elseif ($line -match "^\[Đăng ký\]") { $b = $brushPub }
        elseif ($line -match "Bỏ qua thông báo trùng") { $b = $brushWarn }
        elseif ($line -match "^\[(Email|Học phí|Thời khóa biểu|Thống kê sĩ số)\]") { $b = $brushSub }

        $g.DrawString($line, $fontMono, $b, $paddingX, $y)
        $y += $lineHeight
    }

    $bmp.Save($OutFile, [System.Drawing.Imaging.ImageFormat]::Png)
    $g.Dispose()
    $bmp.Dispose()
}

foreach ($part in $parts) {
    if ($part -match "^## Câu (\d+)") {
        $num = $Matches[1]
        $clean = ($part -replace "``````", "").Trim()
        $outFile = Join-Path $outDir ("cau_" + $num + ".png")
        Render-TerminalImage -Title ("PowerShell — Kết quả kiểm chứng Câu " + $num + " (RabbitMQ Pub/Sub)") -BodyText $clean -OutFile $outFile
        Write-Host ("Created: " + $outFile)
    }
}
