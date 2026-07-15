# openwebui_upload_novel_knowledge.ps1
# Purpose: upload the novel creation Markdown knowledge pack to Open WebUI,
# bind it to the novel workspace models, and run a small quality-chain smoke test.
# Safety:
# - Reads only the configured Markdown knowledge directory.
# - Does not read browser cookies, localStorage, database password hashes, assets, or model weights.
# - Uses OPENWEBUI_ADMIN_PASSWORD only from process environment and never writes it to disk.
# - Writes a report without password or bearer token.

param(
    [string]$BaseUrl = "http://localhost:3000",
    [string]$AdminEmail = "admin@local.openwebui",
    [string]$KnowledgeName = "novel_creation_knowledge",
    [string]$KnowledgeDir = "D:\sd.webui\AI_Project_Assistant\02_openwebui_knowledge\novel_creation_knowledge",
    [string]$ReportDir = "D:\sd.webui\AI_Project_Assistant\07_test_reports"
)

$ErrorActionPreference = "Stop"
Set-StrictMode -Version 2.0

Add-Type -AssemblyName System.Net.Http

function New-HttpMethod {
    param([string]$Method)
    return [System.Net.Http.HttpMethod]::new($Method.ToUpperInvariant())
}

function ConvertTo-JsonText {
    param([object]$Value)
    return (ConvertTo-Json -InputObject $Value -Depth 80 -Compress)
}

function Invoke-OpenWebUIJson {
    param(
        [string]$Method,
        [string]$Path,
        [object]$Body = $null,
        [string]$Token = $null
    )

    $client = [System.Net.Http.HttpClient]::new()
    $client.Timeout = [TimeSpan]::FromMinutes(10)
    $request = $null
    $response = $null
    try {
        $uri = if ($Path.StartsWith("http")) { $Path } else { $BaseUrl.TrimEnd("/") + $Path }
        $request = [System.Net.Http.HttpRequestMessage]::new((New-HttpMethod $Method), $uri)
        if ($Token) {
            $request.Headers.Authorization = [System.Net.Http.Headers.AuthenticationHeaderValue]::new("Bearer", $Token)
        }
        if ($null -ne $Body) {
            $json = ConvertTo-JsonText $Body
            $request.Content = [System.Net.Http.StringContent]::new($json, [System.Text.Encoding]::UTF8, "application/json")
        }

        $response = $client.SendAsync($request).GetAwaiter().GetResult()
        $text = $response.Content.ReadAsStringAsync().GetAwaiter().GetResult()
        if (-not $response.IsSuccessStatusCode) {
            $snippet = if ($text.Length -gt 500) { $text.Substring(0, 500) } else { $text }
            throw "HTTP $([int]$response.StatusCode) $($response.ReasonPhrase) for $Method $Path. $snippet"
        }
        if ([string]::IsNullOrWhiteSpace($text)) { return $null }
        return ($text | ConvertFrom-Json)
    } finally {
        if ($response) { $response.Dispose() }
        if ($request) { $request.Dispose() }
        $client.Dispose()
    }
}

function Invoke-OpenWebUIUpload {
    param(
        [string]$FilePath,
        [string]$KnowledgeId,
        [string]$Token
    )

    $client = [System.Net.Http.HttpClient]::new()
    $client.Timeout = [TimeSpan]::FromMinutes(10)
    $fileStream = $null
    $fileContent = $null
    $multipart = $null
    $request = $null
    $response = $null
    try {
        $uri = $BaseUrl.TrimEnd("/") + "/api/v1/files/?process=true&process_in_background=false"
        $request = [System.Net.Http.HttpRequestMessage]::new((New-HttpMethod "POST"), $uri)
        $request.Headers.Authorization = [System.Net.Http.Headers.AuthenticationHeaderValue]::new("Bearer", $Token)

        $multipart = [System.Net.Http.MultipartFormDataContent]::new()
        $metadataJson = ConvertTo-JsonText @{ knowledge_id = $KnowledgeId }
        $metadataContent = [System.Net.Http.StringContent]::new($metadataJson, [System.Text.Encoding]::UTF8, "application/json")
        $multipart.Add($metadataContent, "metadata")

        $fileInfo = Get-Item -LiteralPath $FilePath
        $fileStream = [System.IO.File]::OpenRead($fileInfo.FullName)
        $fileContent = [System.Net.Http.StreamContent]::new($fileStream)
        $fileContent.Headers.ContentType = [System.Net.Http.Headers.MediaTypeHeaderValue]::Parse("text/markdown")
        $multipart.Add($fileContent, "file", $fileInfo.Name)

        $request.Content = $multipart
        $response = $client.SendAsync($request).GetAwaiter().GetResult()
        $text = $response.Content.ReadAsStringAsync().GetAwaiter().GetResult()
        if (-not $response.IsSuccessStatusCode) {
            $snippet = if ($text.Length -gt 500) { $text.Substring(0, 500) } else { $text }
            throw "HTTP $([int]$response.StatusCode) $($response.ReasonPhrase) while uploading $($fileInfo.Name). $snippet"
        }
        return ($text | ConvertFrom-Json)
    } finally {
        if ($response) { $response.Dispose() }
        if ($request) { $request.Dispose() }
        if ($multipart) { $multipart.Dispose() }
        if ($fileContent) { $fileContent.Dispose() }
        if ($fileStream) { $fileStream.Dispose() }
        $client.Dispose()
    }
}

function Get-ModelForm {
    param(
        [string]$ModelId,
        [object]$ExistingModel,
        [object]$Knowledge
    )

    $knowledgeCollection = @{}
    foreach ($prop in $Knowledge.PSObject.Properties) {
        $knowledgeCollection[$prop.Name] = $prop.Value
    }
    $knowledgeCollection["type"] = "collection"

    $meta = @{}
    if ($ExistingModel -and $ExistingModel.meta) {
        foreach ($prop in $ExistingModel.meta.PSObject.Properties) {
            $meta[$prop.Name] = $prop.Value
        }
    }
    $meta["description"] = "Long-form fiction structure and quality-control knowledge for local novel agents."
    $meta["knowledge"] = @($knowledgeCollection)

    $params = @{}
    if ($ExistingModel -and $ExistingModel.params) {
        foreach ($prop in $ExistingModel.params.PSObject.Properties) {
            $params[$prop.Name] = $prop.Value
        }
    }

    $name = if ($ExistingModel -and $ExistingModel.name) { $ExistingModel.name } else { $ModelId -replace ":latest$", "" }
    $accessGrants = [object[]]@()
    if ($ExistingModel -and $ExistingModel.access_grants) {
        $accessGrants = [object[]]@($ExistingModel.access_grants)
    }
    $isActive = if ($ExistingModel -and ($null -ne $ExistingModel.is_active)) { [bool]$ExistingModel.is_active } else { $true }

    return @{
        id = $ModelId
        base_model_id = $ModelId
        name = $name
        meta = $meta
        params = $params
        access_grants = [object[]]$accessGrants
        is_active = $isActive
    }
}

function Get-ChatText {
    param([object]$Response)
    if ($Response -and $Response.choices -and $Response.choices.Count -gt 0) {
        $choice = $Response.choices[0]
        if ($choice.message -and $choice.message.content) {
            return [string]$choice.message.content
        }
        if ($choice.text) {
            return [string]$choice.text
        }
    }
    return ""
}

function Get-KnowledgeFileItems {
    param(
        [string]$KnowledgeId,
        [string]$Token
    )

    $response = Invoke-OpenWebUIJson -Method "GET" -Path "/api/v1/knowledge/$KnowledgeId/files" -Token $Token
    if ($response -and $response.items) {
        return @($response.items)
    }
    if ($response -is [array]) {
        return @($response)
    }
    return @()
}

if (-not (Test-Path -LiteralPath $KnowledgeDir)) {
    throw "Knowledge directory not found: $KnowledgeDir"
}

$password = [Environment]::GetEnvironmentVariable("OPENWEBUI_ADMIN_PASSWORD", "Process")
if ([string]::IsNullOrWhiteSpace($password)) {
    throw "OPENWEBUI_ADMIN_PASSWORD is required in the current process environment."
}

$localMarkdownFiles = @(Get-ChildItem -LiteralPath $KnowledgeDir -Filter "*.md" -File | Sort-Object Name)
if ($localMarkdownFiles.Count -lt 1) {
    throw "No Markdown files found in $KnowledgeDir"
}

New-Item -ItemType Directory -Force -Path $ReportDir | Out-Null

Write-Host "Signing in to Open WebUI API..."
$signin = Invoke-OpenWebUIJson -Method "POST" -Path "/api/v1/auths/signin" -Body @{
    email = $AdminEmail
    password = $password
}

if (-not $signin.token) {
    throw "Signin succeeded but no token was returned."
}
if ($signin.email -ne $AdminEmail) {
    throw "Signin returned unexpected email: $($signin.email)"
}
if ($signin.role -ne "admin") {
    throw "Signin user is not admin. role=$($signin.role)"
}

$token = [string]$signin.token
Write-Host "Signed in as admin."

Write-Host "Finding or creating Knowledge: $KnowledgeName"
$searchQuery = [System.Uri]::EscapeDataString($KnowledgeName)
$searchResult = Invoke-OpenWebUIJson -Method "GET" -Path "/api/v1/knowledge/search?query=$searchQuery" -Token $token
$searchItems = @()
if ($searchResult -and ($searchResult.PSObject.Properties.Name -contains "items")) {
    $searchItems = @($searchResult.items)
} elseif ($searchResult -is [array]) {
    $searchItems = @($searchResult)
} elseif ($searchResult) {
    $searchItems = @($searchResult)
}
$knowledge = $null
foreach ($item in $searchItems) {
    $nameProperty = $item.PSObject.Properties["name"]
    if ($nameProperty -and $nameProperty.Value -eq $KnowledgeName) {
        $knowledge = $item
        break
    }
}
if (-not $knowledge) {
    $knowledge = Invoke-OpenWebUIJson -Method "POST" -Path "/api/v1/knowledge/create" -Token $token -Body @{
        name = $KnowledgeName
        description = "Original long-form fiction creation knowledge base: structure, plot engine, logic closure, foreshadowing, anti-cliche checks, maintenance tables, and chapter quality gates."
        access_grants = @()
    }
}
if (-not $knowledge.id) {
    throw "Knowledge create/search did not return an id."
}
$knowledgeId = [string]$knowledge.id
Write-Host "Knowledge id: $knowledgeId"

$existingKnowledgeFiles = @(Get-KnowledgeFileItems -KnowledgeId $knowledgeId -Token $token)
$existingFileNames = @{}
foreach ($existingFile in $existingKnowledgeFiles) {
    if ($existingFile.filename) {
        $existingFileNames[[string]$existingFile.filename] = $true
    }
}

$uploaded = New-Object System.Collections.Generic.List[object]
$skipped = New-Object System.Collections.Generic.List[string]
foreach ($file in $localMarkdownFiles) {
    if ($existingFileNames.ContainsKey($file.Name)) {
        Write-Host "Skipping existing $($file.Name)"
        $skipped.Add($file.Name) | Out-Null
        continue
    }
    Write-Host "Uploading $($file.Name)"
    $uploadResult = Invoke-OpenWebUIUpload -FilePath $file.FullName -KnowledgeId $knowledgeId -Token $token
    $uploaded.Add([pscustomobject]@{
        local_name = $file.Name
        file_id = $uploadResult.id
        status = $uploadResult.status
    }) | Out-Null
}

Start-Sleep -Seconds 2
$knowledgeFileItems = @(Get-KnowledgeFileItems -KnowledgeId $knowledgeId -Token $token)
$knowledgeFileCount = @($knowledgeFileItems).Count
Write-Host "Knowledge file count: $knowledgeFileCount"

$modelIds = @(
    "novel-architect:latest",
    "novel-planner:latest",
    "novel-writer:latest",
    "novel-reviewer:latest",
    "novel-continuity-auditor:latest"
)

$modelResults = New-Object System.Collections.Generic.List[object]
foreach ($modelId in $modelIds) {
    $encodedModelId = [System.Uri]::EscapeDataString($modelId)
    $existing = $null
    try {
        $existing = Invoke-OpenWebUIJson -Method "GET" -Path "/api/v1/models/model?id=$encodedModelId" -Token $token
    } catch {
        $existing = $null
    }

    $form = Get-ModelForm -ModelId $modelId -ExistingModel $existing -Knowledge $knowledge
    if ($existing) {
        Invoke-OpenWebUIJson -Method "POST" -Path "/api/v1/models/model/update" -Token $token -Body $form | Out-Null
        $action = "updated"
    } else {
        Invoke-OpenWebUIJson -Method "POST" -Path "/api/v1/models/create" -Token $token -Body $form | Out-Null
        $action = "created"
    }

    $verified = Invoke-OpenWebUIJson -Method "GET" -Path "/api/v1/models/model?id=$encodedModelId" -Token $token
    $boundKnowledge = @()
    if ($verified.meta -and $verified.meta.knowledge) {
        $boundKnowledge = @($verified.meta.knowledge | ForEach-Object { $_.id })
    }
    $modelResults.Add([pscustomobject]@{
        model = $modelId
        action = $action
        knowledge_bound = ($boundKnowledge -contains $knowledgeId)
    }) | Out-Null
    Write-Host "Model $modelId $action; bound=$($boundKnowledge -contains $knowledgeId)"
}

Write-Host "Running architect smoke test..."
$architectPrompt = @"
Use the bound novel_creation_knowledge. Before chapter 1 of a dark suspense novel, list the required structure decisions: main story question, protagonist goal, opposing force, stakes, stage climax, and functions of chapters 1-3. Keep it concise.
"@
$architectResponse = Invoke-OpenWebUIJson -Method "POST" -Path "/api/v1/chat/completions" -Token $token -Body @{
    model = "novel-architect:latest"
    messages = @(
        @{ role = "user"; content = $architectPrompt }
    )
    stream = $false
    max_tokens = 600
    temperature = 0.2
}
$architectText = Get-ChatText $architectResponse

Write-Host "Running reviewer smoke test..."
$reviewerPrompt = @"
Use the bound novel_creation_knowledge and review this test chapter plan.

Plan: The protagonist receives an anonymous message, immediately guesses the murderer, calls the police, and the case is solved by coincidence. No personal cost, no false lead, no changed relationship, no unresolved question.

Return: scores from 1 to 5 for plot progress, character consistency, suspense tension, chapter function, prose direction, boundary compliance; list structure problems, anti-cliche judgment, and exactly one revision item for the next pass.
"@
$reviewerResponse = Invoke-OpenWebUIJson -Method "POST" -Path "/api/v1/chat/completions" -Token $token -Body @{
    model = "novel-reviewer:latest"
    messages = @(
        @{ role = "user"; content = $reviewerPrompt }
    )
    stream = $false
    max_tokens = 600
    temperature = 0.2
}
$reviewerText = Get-ChatText $reviewerResponse

$timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
$reportPath = Join-Path $ReportDir "OpenWebUI_knowledge_api_upload_$timestamp.md"
$allBound = -not (@($modelResults | Where-Object { -not $_.knowledge_bound }).Count -gt 0)
$expectedMd = $localMarkdownFiles.Count

$report = New-Object System.Collections.Generic.List[string]
$report.Add("# Open WebUI Knowledge API Upload Report")
$report.Add("")
$report.Add("Generated: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')")
$report.Add("")
$report.Add("## Scope")
$report.Add("")
$report.Add("- Base URL: $BaseUrl")
$report.Add("- Admin email: $AdminEmail")
$report.Add("- Knowledge name: $KnowledgeName")
$report.Add("- Knowledge ID: $knowledgeId")
$report.Add("- Local Markdown files: $expectedMd")
$report.Add("- Knowledge files visible by API: $knowledgeFileCount")
$report.Add("- Password/token stored in report: no")
$report.Add("")
$report.Add("## Uploaded Markdown")
$report.Add("")
foreach ($item in $uploaded) {
    $report.Add("- $($item.local_name) -> file_id=$($item.file_id), status=$($item.status)")
}
if ($skipped.Count -gt 0) {
    $report.Add("")
    $report.Add("## Skipped Existing Markdown")
    $report.Add("")
    foreach ($name in $skipped) {
        $report.Add("- $name")
    }
}
$report.Add("")
$report.Add("## Model Binding")
$report.Add("")
foreach ($item in $modelResults) {
    $report.Add("- $($item.model): $($item.action), knowledge_bound=$($item.knowledge_bound)")
}
$report.Add("")
$report.Add("## Smoke Test Summary")
$report.Add("")
$report.Add("### novel-architect")
$report.Add("")
$report.Add(($architectText.Trim()))
$report.Add("")
$report.Add("### novel-reviewer")
$report.Add("")
$report.Add(($reviewerText.Trim()))
$report.Add("")
$report.Add("## Result")
$report.Add("")
$resultStatus = if (($knowledgeFileCount -ge $expectedMd) -and $allBound -and $architectText -and $reviewerText) { "PASS" } else { "CHECK_NEEDED" }
$report.Add("- Status: $resultStatus")
$report.Add("- Knowledge file threshold met: $($knowledgeFileCount -ge $expectedMd)")
$report.Add("- All model bindings verified: $allBound")
$report.Add("- Architect response present: $([bool]$architectText)")
$report.Add("- Reviewer response present: $([bool]$reviewerText)")

$report | Set-Content -LiteralPath $reportPath -Encoding UTF8

Write-Host "REPORT_PATH=$reportPath"
Write-Host "RESULT_STATUS=$resultStatus"
Write-Host "LOCAL_MARKDOWN_COUNT=$expectedMd"
Write-Host "KNOWLEDGE_FILE_COUNT=$knowledgeFileCount"
Write-Host "ALL_MODEL_BINDINGS_VERIFIED=$allBound"
