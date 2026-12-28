param(
  [Parameter(Mandatory = $true)][string]$PptxPath,
  [Parameter(Mandatory = $true)][string]$PdfPath
)
$ErrorActionPreference = 'Stop'
$ppt = $null
$pres = $null
$hadPres = $false
try {
  $ppt = New-Object -ComObject PowerPoint.Application
  $hadPres = ($ppt.Presentations.Count -gt 0)
  # Open(FileName, ReadOnly, Untitled, WithWindow=0) keeps window hidden safely
  $pres = $ppt.Presentations.Open($PptxPath, -1, 0, 0)
  # ppSaveAsPDF = 32
  $pres.SaveAs($PdfPath, 32)
  Write-Output "Exported PPTX -> PDF successfully: $PdfPath"
} finally {
  if ($pres -ne $null) { $pres.Close() }
  if ($ppt -ne $null -and (-not $hadPres)) { $ppt.Quit() }
}
