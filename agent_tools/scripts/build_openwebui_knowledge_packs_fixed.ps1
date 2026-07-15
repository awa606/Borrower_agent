# build_openwebui_knowledge_packs_fixed.ps1
# Purpose: Merge many small project documents into a few Open WebUI knowledge packs.
# This script uses ASCII-only script text to avoid Windows PowerShell encoding parser errors.

$ErrorActionPreference = "Stop"

$Source = "D:\sd.webui\AI_Project_Assistant\02_openwebui_knowledge\upload_batch_001"
$Out = "D:\sd.webui\AI_Project_Assistant\02_openwebui_knowledge\upload_packs_001"

New-Item -ItemType Directory -Force -Path $Out | Out-Null

$AllowedExt = @(".md", ".txt", ".json", ".yaml", ".yml", ".csv")

if (-not (Test-Path -LiteralPath $Source)) {
    Write-Host "ERROR: Source folder not found:"
    Write-Host $Source
    Write-Host "Please create upload_batch_001 first."
    exit 1
}

$Files = Get-ChildItem -LiteralPath $Source -Recurse -File -ErrorAction SilentlyContinue |
    Where-Object { $AllowedExt -contains $_.Extension.ToLowerInvariant() } |
    Sort-Object FullName

function Get-UniqueFiles {
    param([object[]]$InputFiles)

    if ($null -eq $InputFiles) {
        return @()
    }

    return @($InputFiles | Sort-Object FullName -Unique)
}

function Write-KnowledgePack {
    param(
        [string]$PackPath,
        [object[]]$InputFiles,
        [string]$Title
    )

    $lines = New-Object System.Collections.Generic.List[string]

    [void]$lines.Add("# " + $Title)
    [void]$lines.Add("")
    [void]$lines.Add("Generated: " + (Get-Date).ToString("yyyy-MM-dd HH:mm:ss"))
    [void]$lines.Add("")
    [void]$lines.Add("This file is a merged Open WebUI knowledge pack.")
    [void]$lines.Add("")

    $unique = @(Get-UniqueFiles $InputFiles)

    if ($unique.Count -eq 0) {
        [void]$lines.Add("No source files matched this pack.")
    }

    foreach ($file in $unique) {
        [void]$lines.Add("")
        [void]$lines.Add("---")
        [void]$lines.Add("")
        [void]$lines.Add("## Source File")
        [void]$lines.Add("")
        [void]$lines.Add('`' + $file.FullName + '`')
        [void]$lines.Add("")
        [void]$lines.Add("## Content")
        [void]$lines.Add("")

        try {
            $text = Get-Content -LiteralPath $file.FullName -Raw -Encoding UTF8

            if ([string]::IsNullOrWhiteSpace($text)) {
                [void]$lines.Add("[EMPTY FILE]")
            } else {
                [void]$lines.Add($text)
            }
        } catch {
            [void]$lines.Add("[READ FAILED] " + $_.Exception.Message)
        }
    }

    $Utf8Bom = New-Object System.Text.UTF8Encoding($true)
    [System.IO.File]::WriteAllLines($PackPath, $lines, $Utf8Bom)
}

$projectControl = @($Files | Where-Object {
    ($_.FullName -match "00_project_control") -or
    ($_.Name -match "AGENTS|MODEL_ROUTING|LOCAL_PATHS|STAGE_PLAN|PROJECT_STATUS")
})

$systemPrompts = @($Files | Where-Object {
    ($_.FullName -match "01_system_prompts")
})

$comicDocs = @($Files | Where-Object {
    ($_.FullName -match "comic_project") -or
    ($_.FullName -match "comic_project_docs")
})

$comfyDocs = @($Files | Where-Object {
    ($_.FullName -match "comfyui_workflow") -or
    ($_.FullName -match "ComfyUI") -or
    ($_.Name -match "workflow")
})

$modelLoraDocs = @($Files | Where-Object {
    ($_.Name -match "model|lora|LoRA|training|caption|strategy|route")
})

$scriptIndexDocs = @($Files | Where-Object {
    ($_.Name -match "script|index|inventory|manifest|report|log") -or
    ($_.Extension.ToLowerInvariant() -eq ".csv")
})

Write-KnowledgePack `
    -PackPath (Join-Path $Out "01_project_control_pack.md") `
    -InputFiles $projectControl `
    -Title "01 Project Control Knowledge Pack"

Write-KnowledgePack `
    -PackPath (Join-Path $Out "02_system_prompts_pack.md") `
    -InputFiles $systemPrompts `
    -Title "02 System Prompts Knowledge Pack"

Write-KnowledgePack `
    -PackPath (Join-Path $Out "03_comic_project_docs_pack.md") `
    -InputFiles $comicDocs `
    -Title "03 Comic Project Docs Knowledge Pack"

Write-KnowledgePack `
    -PackPath (Join-Path $Out "04_comfyui_workflow_docs_pack.md") `
    -InputFiles $comfyDocs `
    -Title "04 ComfyUI Workflow Docs Knowledge Pack"

Write-KnowledgePack `
    -PackPath (Join-Path $Out "05_model_and_lora_strategy_pack.md") `
    -InputFiles $modelLoraDocs `
    -Title "05 Model And LoRA Strategy Knowledge Pack"

Write-KnowledgePack `
    -PackPath (Join-Path $Out "06_scripts_and_index_pack.md") `
    -InputFiles $scriptIndexDocs `
    -Title "06 Scripts And Index Knowledge Pack"

$ManifestPath = Join-Path $Out "knowledge_packs_manifest.csv"

Get-ChildItem -LiteralPath $Out -File |
    Select-Object Name, @{Name="Size_KB";Expression={[math]::Round($_.Length / 1KB, 2)}}, FullName |
    Export-Csv -Path $ManifestPath -NoTypeInformation -Encoding UTF8

Write-Host ""
Write-Host "Knowledge packs created:"
Get-ChildItem -LiteralPath $Out -File |
    Select-Object Name, @{Name="Size_KB";Expression={[math]::Round($_.Length / 1KB, 2)}} |
    Format-Table -AutoSize

Write-Host ""
Write-Host "Upload these .md files to Open WebUI Knowledge:"
Write-Host $Out