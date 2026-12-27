# Windows PowerShell 5.1 or PowerShell 7 on Windows. Originals are read-only.
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$InputDir,
    [Parameter(Mandatory)][string]$OutputPath,
    [string]$Title = 'WARDROBE',
    [ValidateRange(1, 10)][int]$Columns
)

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
$root = Get-Item -LiteralPath $InputDir
if (-not $root.PSIsContainer) { throw 'InputDir must be a folder.' }
$dest = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($OutputPath)
if ($dest -notmatch '\.jpe?g$') { throw 'Use a .jpg or .jpeg output path.' }
if (Test-Path -LiteralPath $dest) { throw "Output already exists: $dest" }

$files = @(Get-ChildItem -LiteralPath $root.FullName -Recurse -File -Filter '*.png' |
    Sort-Object FullName)
$count = $files.Count
if (!$count) { throw 'No PNGs found.' }
if (!$Columns) { $Columns = [Math]::Min(10, [int][Math]::Ceiling([Math]::Sqrt(2.2 * $count))) }
$cols = [Math]::Min($Columns, $count)
$rows = [int][Math]::Ceiling($count / $cols)
$width = 60 + 388 * $cols
$height = 132 + 660 * $rows
if ($height -gt 16000 -or $width * $height -gt 32000000) {
    throw 'Sheet exceeds 16000 px in height or 32 MP. Increase Columns or preview smaller groups.'
}

$sheet = [Drawing.Bitmap]::new($width, $height, [Drawing.Imaging.PixelFormat]::Format24bppRgb)
$g = [Drawing.Graphics]::FromImage($sheet)
$panel = [Drawing.SolidBrush]::new([Drawing.Color]::FromArgb(233, 235, 237))
$heading = [Drawing.Font]::new('Malgun Gothic', 34, 'Bold', 'Pixel')
$label = [Drawing.Font]::new('Malgun Gothic', 22, 'Bold', 'Pixel')
$format = [Drawing.StringFormat]::new()
$format.FormatFlags = 'NoWrap'
$format.Trimming = 'EllipsisPath'
$quality = [Drawing.Imaging.EncoderParameters]::new(1)
try {
    $g.InterpolationMode = 'HighQualityBicubic'
    $g.PixelOffsetMode = 'HighQuality'
    $g.TextRenderingHint = 'AntiAliasGridFit'
    $g.Clear([Drawing.Color]::FromArgb(250, 250, 249))
    $ink = [Drawing.Brushes]::MidnightBlue
    $g.DrawString($Title, $heading, $ink, [Drawing.RectangleF]::new(35, 25, $width-180, 60), $format)
    $g.DrawString("$count PNG", $label, [Drawing.Brushes]::SlateGray, $width-140, 39)

    for ($i = 0; $i -lt $count; $i++) {
        $x = 40 + 388 * ($i % $cols)
        $y = 114 + 660 * [Math]::Floor($i / $cols)
        $g.FillRectangle($panel, $x, $y, 368, 578)
        $img = [Drawing.Image]::FromFile($files[$i].FullName)
        try {
            $scale = [Math]::Min(360 / $img.Width, 540 / $img.Height)
            $w = $img.Width * $scale
            $h = $img.Height * $scale
            $g.DrawImage($img, [Drawing.RectangleF]::new($x+(368-$w)/2, $y+(578-$h)/2, $w, $h))
        } finally { $img.Dispose() }
        $name = $files[$i].FullName.Substring($root.FullName.Length).TrimStart('\', '/')
        $name = ($name -replace '\.png$', '') -replace '\\', ' / '
        $g.DrawString($name, $label, $ink, [Drawing.RectangleF]::new($x, $y+588, 368, 50), $format)
    }
    $codec = [Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | Where-Object MimeType -EQ 'image/jpeg'
    $quality.Param[0] = [Drawing.Imaging.EncoderParameter]::new([Drawing.Imaging.Encoder]::Quality, [long]95)
    [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($dest))
    $stream = [IO.File]::Open($dest, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write)
    try { $sheet.Save($stream, $codec, $quality) } finally { $stream.Dispose() }
    Write-Output $dest
} finally {
    foreach ($item in @($quality, $format, $label, $heading, $panel, $g, $sheet)) { $item.Dispose() }
}
