# build_openwebui_knowledge_packs_fixed.ps1
# Purpose: merge Open WebUI knowledge upload files into several Markdown packs.
# Safe: this script only reads source files and creates new pack files. It does not move/delete/modify originals.
# Encoding-safe version: ASCII-only script text to avoid Windows PowerShell 5.1 UTF-8 parsing issues.

$Source = "D:\sd.webui\AI_Project_Assistant\02_openwebui_knowledge\upload_batch_001"
$Out = "D:\sd.webui\AI_Project_Assistant\02_openwebui_knowledge\upload_packs_001"

New-Item -ItemType Directory -Force -Path $Out | Out-Null

$AllowedExt = @(".md", ".txt", ".json", ".yaml", ".yml", ".csv")

if (-not (Test-Path $Source)) {
    Write-Host "Source folder not found: $Source"
    Write-Host "Please create upload_batch_001 first, then rerun this script."
    exit 1
}

$Files = Get-ChildItem -Path $Source -Recurse -File -ErrorAction SilentlyContinue |
    Where-Object { $AllowedExt -contains $_.Extension.ToLower() } |
    Sort-Object FullName

function Get-UniqueFiles {
    param([array]$Arr)
    if ($null -eq $Arr) { return @() }
    return @($Arr | Sort-Object FullName -Unique)
}

function Write-Pack {
    param(
        [string]$PackPath,
        [array]$InputFiles,
        [string]$Title
    )

    $InputFiles = Get-UniqueFiles $InputFiles

    $content = New-Object System.Collections.Generic.List[string]
    $content.Add("# $Title")
    $content.Add("")
    $content.Add("Generated: $(Get-Date)")
    $content.Add("")
    $content.Add("Note: This file is merged from local project documents for Open WebUI Knowledge.")
    $content.Add("")
    $content.Add("Total source files: $($InputFiles.Count)")
    $content.Add("")

    foreach ($file in $InputFiles) {
        $content.Add("")
        $content.Add("---")
        $content.Add("")
        $content.Add("## Source File")
        $content.Add("")
        $content.Add("`$($file.FullName)`")
        $content.Add("")
        $content.Add("## Content")
        $content.Add("")

        try {
            $text = Get-Content -LiteralPath $file.FullName -Raw -Encoding UTF8
            $content.Add($text)
        } catch {
            $content.Add("[READ_FAILED: $($_.Exception.Message)]")
        }
    }

    # Windows PowerShell 5.1 writes UTF-8 with BOM for -Encoding UTF8, which is compatible.
    $content | Set-Content -Path $PackPath -Encoding UTF8
}

$projectControl = $Files | Where-Object {
    $_.FullName -match "00_project_control|AGENTS|MODEL_ROUTING|LOCAL_PATHS|STAGE_PLAN|PROJECT_STATUS"
}

$systemPrompts = $Files | Where-Object {
    $_.FullName -match "01_system_prompts"
}

$comicDocs = $Files | Where-Object {
    $_.FullName -match "comic_project_docs|comic_project\\docs|comic_project_docs"
}

$comfyDocs = $Files | Where-Object {
    $_.FullName -match "comfyui_workflow|ComfyUI|workflow"
}

$modelLoraDocs = $Files | Where-Object {
    $_.Name -match "model|lora|LoRA|training|caption|strategy|route|workflow"
}

$scriptIndexDocs = $Files | Where-Object {
    $_.Name -match "script|index|inventory|manifest|csv|report|log" -or $_.Extension -eq ".csv"
}

Write-Pack `
    -PackPath (Join-Path $Out "01_project_control_pack.md") `
    -InputFiles $projectControl `
    -Title "01 Project Control Knowledge Pack"

Write-Pack `
    -PackPath (Join-Path $Out "02_system_prompts_pack.md") `
    -InputFiles $systemPrompts `
    -Title "02 System Prompts Knowledge Pack"

Write-Pack `
    -PackPath (Join-Path $Out "03_comic_project_docs_pack.md") `
    -InputFiles $comicDocs `
    -Title "03 Comic Project Docs Knowledge Pack"

Write-Pack `
    -PackPath (Join-Path $Out "04_comfyui_workflow_docs_pack.md") `
    -InputFiles $comfyDocs `
    -Title "04 ComfyUI Workflow Docs Knowledge Pack"

Write-Pack `
    -PackPath (Join-Path $Out "05_model_and_lora_strategy_pack.md") `
    -InputFiles $modelLoraDocs `
    -Title "05 Model And LoRA Strategy Knowledge Pack"

Write-Pack `
    -PackPath (Join-Path $Out "06_scripts_and_index_pack.md") `
    -InputFiles $scriptIndexDocs `
    -Title "06 Scripts And Index Knowledge Pack"

Get-ChildItem -Path $Out -File |
    Select-Object Name, Length, FullName |
    Export-Csv -Path (Join-Path $Out "knowledge_packs_manifest.csv") -NoTypeInformation -Encoding UTF8

Write-Host ""
Write-Host "Knowledge packs created:"
Get-ChildItem -Path $Out -File | Select-Object Name, @{Name="Size_KB";Expression={[math]::Round($_.Length/1KB,2)}}
Write-Host ""
Write-Host "Upload these .md files to Open WebUI Knowledge:"
Write-Host $Out
