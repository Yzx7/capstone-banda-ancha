# Exporta un .docx a PDF con Word en una instancia propia, sin propiedades del autor.
param([string]$Docx, [string]$Pdf)
$ErrorActionPreference = 'Stop'
$word = New-Object -ComObject Word.Application
$word.DisplayAlerts = 0
try {
  $doc = $word.Documents.Open($Docx, $false, $true, $false)
  foreach ($t in $doc.TablesOfContents) { $t.Update() }
  $doc.ExportAsFixedFormat($Pdf, 17, $false, 0, 0, 1, 1, 0, $false, $true, 1)
  $doc.Close($false)
} finally { $word.Quit() }
