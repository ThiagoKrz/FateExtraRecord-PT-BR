# Recebe apenas imagens em memoria pelo stdin do painel. Nao grava capturas.
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null = [Windows.Media.Ocr.OcrEngine,Windows.Foundation,ContentType=WindowsRuntime]
$null = [Windows.Graphics.Imaging.BitmapDecoder,Windows.Graphics.Imaging,ContentType=WindowsRuntime]
$null = [Windows.Globalization.Language,Windows.Globalization,ContentType=WindowsRuntime]
$awaitMethod = [System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
    $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation' + [char]96 + '1'
} | Select-Object -First 1
function Read-Result($op, [Type]$type) {
    $task = $awaitMethod.MakeGenericMethod($type).Invoke($null, @($op))
    $task.GetAwaiter().GetResult()
}
$engines = @{}
while ($null -ne ($line = [Console]::ReadLine())) {
    $image = $null
    $stream = $null
    try {
        $lang,$png = $line.Split(' ',2)
        if (!$engines.ContainsKey($lang)) {
            $choices = if ($lang -eq 'ja') { @('ja') } else { @('pt-BR','pt-PT','en-US','en-GB') }
            foreach ($tag in $choices) {
                $engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage([Windows.Globalization.Language]::new($tag))
                if ($engine) { $engines[$lang]=$engine; break }
            }
            if (!$engines[$lang]) { throw 'Idioma de OCR indisponivel no Windows.' }
        }
        $mem = [IO.MemoryStream]::new([Convert]::FromBase64String($png))
        $stream = [IO.WindowsRuntimeStreamExtensions]::AsRandomAccessStream($mem)
        $decoder = Read-Result ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)) ([Windows.Graphics.Imaging.BitmapDecoder])
        $image = Read-Result ($decoder.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
        $ocr = Read-Result ($engines[$lang].RecognizeAsync($image)) ([Windows.Media.Ocr.OcrResult])
        $text = ($ocr.Lines | ForEach-Object { $_.Text }) -join [char]10
        [Console]::WriteLine('OK:' + [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($text)))
    } catch {
        [Console]::WriteLine('ER:' + [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes($_.Exception.Message)))
    } finally {
        if ($image) { $image.Dispose() }
        if ($stream) { $stream.Dispose() }
    }
}
