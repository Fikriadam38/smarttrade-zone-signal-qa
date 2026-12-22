param(
  [Parameter(Mandatory = $true)][string]$DocxPath,
  [Parameter(Mandatory = $true)][string]$PdfPath
)
$ErrorActionPreference = 'Stop'
$word = $null
$doc = $null
$hadDocs = $false
try {
  $word = New-Object -ComObject Word.Application
  $hadDocs = ($word.Documents.Count -gt 0)
  if (-not $hadDocs) { $word.Visible = $false }
  $word.DisplayAlerts = 0
  $doc = $word.Documents.Open($DocxPath)
  $doc.Repaginate()
  $doc.Fields.Update() | Out-Null
  foreach ($t in $doc.TablesOfContents) { $t.Update() }
  foreach ($f in $doc.TablesOfFigures) { $f.Update() }
  $doc.Repaginate()
  $doc.Save()
  $doc.ExportAsFixedFormat($PdfPath, 17)
  Write-Output "Exported PDF successfully: $PdfPath"
} finally {
  if ($doc -ne $null) { $doc.Close($false) }
  if ($word -ne $null -and (-not $hadDocs)) { $word.Quit() }
}
