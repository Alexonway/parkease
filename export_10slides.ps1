$pptxPath = "C:\Users\Admin\.gemini\antigravity\scratch\parkease\E_Parking_Smart_System_10Slide_Presentation.pptx"
$outputDir = "C:\Users\Admin\.gemini\antigravity\scratch\parkease\presentation_previews"

if (!(Test-Path $outputDir)) {
    New-Item -ItemType Directory -Path $outputDir -Force | Out-Null
}

try {
    $pptApp = New-Object -ComObject PowerPoint.Application
    $presentation = $pptApp.Presentations.Open($pptxPath, [Microsoft.Office.Core.MsoTriState]::msoFalse, [Microsoft.Office.Core.MsoTriState]::msoFalse, [Microsoft.Office.Core.MsoTriState]::msoFalse)
    
    $i = 1
    foreach ($slide in $presentation.Slides) {
        $imgPath = Join-Path $outputDir ("slide_{0:D2}.png" -f $i)
        $slide.Export($imgPath, "PNG", 1920, 1080)
        $i++
    }
    
    $presentation.Close()
    $pptApp.Quit()
    [System.Runtime.Interopservices.Marshal]::ReleaseComObject($pptApp) | Out-Null
    Write-Host "Exported $i slides successfully."
} catch {
    Write-Host "Error exporting: $_"
}
