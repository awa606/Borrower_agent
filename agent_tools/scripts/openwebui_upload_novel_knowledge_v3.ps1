# openwebui_upload_novel_knowledge_v3.ps1
# Purpose: upload the v3 novel creation Markdown knowledge pack to Open WebUI,
# add processed files to the Knowledge collection, bind local novel workspace
# models, and run smoke tests only when models are visible through /api/models.
# Safety:
# - Reads only the configured Markdown knowledge directory.
# - Does not read browser cookies, localStorage, database password hashes, assets, or model weights.
# - Prefers OPENWEBUI_API_KEY; falls back to OPENWEBUI_ADMIN_PASSWORD only from process environment.
# - Writes a report without password, API key, JWT, or bearer token.

param(
    [string]$BaseUrl = "http://localhost:3000",
    [string]$AdminEmail = "admin@local.openwebui",
    [string]$KnowledgeName = "novel_creation_knowledge_v3",
    [string]$KnowledgeDir = "D:\sd.webui\AI_Project_Assistant\02_openwebui_knowledge\novel_creation_knowledge_v3",
    [string]$ReportDir = "D:\sd.webui\AI_Project_Assistant\07_test_reports",
    [ValidateSet("Auto", "ApiKey", "Password")]
    [string]$AuthMode = "Auto",
    [string]$OllamaHostUrl = "http://localhost:11434",
    [string]$ContainerOllamaUrl = "http://host.docker.internal:11434",
    [string]$OpenWebUIContainerName = "open-webui",
    [switch]$SkipProviderPrecheck,
    [int]$ProcessingTimeoutSec = 300,
    [int]$ProcessingPollSec = 2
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

function Test-HttpJsonEndpoint {
    param(
        [string]$Url,
        [int]$TimeoutSec = 10
    )

    try {
        $request = [System.Net.HttpWebRequest]::Create($Url)
        $request.Method = "GET"
        $request.Timeout = $TimeoutSec * 1000
        $request.ReadWriteTimeout = $TimeoutSec * 1000
        $response = $request.GetResponse()
        try {
            return [pscustomobject]@{
                ok = $true
                status = [int]$response.StatusCode
                error = ""
            }
        } finally {
            $response.Dispose()
        }
    } catch {
        return [pscustomobject]@{
            ok = $false
            status = 0
            error = [string]$_.Exception.Message
        }
    }
}

function Test-ContainerHttpEndpoint {
    param(
        [string]$ContainerName,
        [string]$Url
    )

    try {
        $output = & docker exec $ContainerName python -c "import urllib.request; r=urllib.request.urlopen('$Url', timeout=10); print(r.status)" 2>&1
        $text = ($output | Out-String).Trim()
        return [pscustomobject]@{
            ok = ($LASTEXITCODE -eq 0 -and $text -match "200")
            status = $text
            error = if ($LASTEXITCODE -eq 0) { "" } else { $text }
        }
    } catch {
        return [pscustomobject]@{
            ok = $false
            status = ""
            error = [string]$_.Exception.Message
        }
    }
}

function Get-OpenWebUILogSnippet {
    param(
        [string]$FileId,
        [string]$ContainerName
    )

    try {
        $logs = & docker logs $ContainerName --tail 300 2>&1
        $matches = @($logs | Select-String -Pattern ([Regex]::Escape($FileId)), "Cannot connect to host", "Error processing file", "Traceback", "ClientConnectorError" -CaseSensitive:$false)
        if ($matches.Count -eq 0) {
            return ""
        }
        $lines = @($matches | Select-Object -Last 20 | ForEach-Object { $_.Line })
        return ($lines -join "`n")
    } catch {
        return "Could not read docker logs for $ContainerName. $($_.Exception.Message)"
    }
}

function Assert-ProviderPrecheck {
    param()

    $hostResult = Test-HttpJsonEndpoint -Url ($OllamaHostUrl.TrimEnd("/") + "/api/tags")
    if (-not $hostResult.ok) {
        throw "Ollama host API is not reachable at $OllamaHostUrl. $($hostResult.error)"
    }

    $containerResult = Test-ContainerHttpEndpoint -ContainerName $OpenWebUIContainerName -Url ($ContainerOllamaUrl.TrimEnd("/") + "/api/tags")
    if (-not $containerResult.ok) {
        throw "Open WebUI container cannot reach Ollama at $ContainerOllamaUrl. $($containerResult.error)"
    }

    return [pscustomobject]@{
        host_ollama = "ok"
        container_ollama = "ok"
        ollama_host_url = $OllamaHostUrl
        container_ollama_url = $ContainerOllamaUrl
    }
}

function Test-OpenWebUIAuthToken {
    param(
        [string]$Token,
        [string]$ProbeKnowledgeName
    )

    try {
        $probeQuery = [System.Uri]::EscapeDataString($ProbeKnowledgeName)
        Invoke-OpenWebUIJson -Method "GET" -Path "/api/v1/knowledge/search?query=$probeQuery" -Token $Token | Out-Null
        return [pscustomobject]@{
            ok = $true
            unauthorized = $false
            error = ""
        }
    } catch {
        $message = [string]$_.Exception.Message
        return [pscustomobject]@{
            ok = $false
            unauthorized = ($message -match "401" -or $message -match "Unauthorized")
            error = $message
        }
    }
}

function Invoke-OpenWebUIUpload {
    param(
        [string]$FilePath,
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

function Get-ObjectPropertyValue {
    param(
        [object]$Object,
        [string[]]$Names
    )
    if (-not $Object) { return $null }
    foreach ($name in $Names) {
        $property = $Object.PSObject.Properties[$name]
        if ($property -and $null -ne $property.Value) {
            return $property.Value
        }
    }
    return $null
}

function Get-KnowledgeFileName {
    param([object]$Item)
    $direct = Get-ObjectPropertyValue -Object $Item -Names @("filename", "name")
    if ($direct) { return [string]$direct }
    $file = Get-ObjectPropertyValue -Object $Item -Names @("file")
    if ($file) {
        $nested = Get-ObjectPropertyValue -Object $file -Names @("filename", "name")
        if ($nested) { return [string]$nested }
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

function Wait-OpenWebUIFileProcessing {
    param(
        [string]$FileId,
        [string]$Token
    )

    $deadline = (Get-Date).AddSeconds($ProcessingTimeoutSec)
    $lastStatus = ""
    while ((Get-Date) -lt $deadline) {
        $statusResponse = Invoke-OpenWebUIJson -Method "GET" -Path "/api/v1/files/$FileId/process/status" -Token $Token
        $status = [string](Get-ObjectPropertyValue -Object $statusResponse -Names @("status"))
        if ([string]::IsNullOrWhiteSpace($status)) {
            return "unknown"
        }
        $lastStatus = $status
        if ($status -eq "completed") {
            return $status
        }
        if ($status -eq "failed") {
            $errorText = [string](Get-ObjectPropertyValue -Object $statusResponse -Names @("error", "message", "detail"))
            $logSnippet = Get-OpenWebUILogSnippet -FileId $FileId -ContainerName $OpenWebUIContainerName
            if ($logSnippet) {
                throw "File processing failed for $FileId. $errorText`nOpen WebUI log summary:`n$logSnippet"
            }
            throw "File processing failed for $FileId. $errorText"
        }
        Start-Sleep -Seconds $ProcessingPollSec
    }
    throw "File processing timed out for $FileId. Last status=$lastStatus"
}

function Add-FileToKnowledge {
    param(
        [string]$KnowledgeId,
        [string]$FileId,
        [string]$Token
    )
    return Invoke-OpenWebUIJson -Method "POST" -Path "/api/v1/knowledge/$KnowledgeId/file/add" -Token $Token -Body @{
        file_id = $FileId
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
    $meta["description"] = "Novel creation knowledge v3 for local fiction agents."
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

function Get-AvailableModelIds {
    param([string]$Token)
    $response = Invoke-OpenWebUIJson -Method "GET" -Path "/api/models" -Token $Token
    $items = @()
    if ($response -and $response.data) {
        $items = @($response.data)
    } elseif ($response -and $response.models) {
        $items = @($response.models)
    } elseif ($response -is [array]) {
        $items = @($response)
    }

    $ids = New-Object System.Collections.Generic.List[string]
    foreach ($item in $items) {
        $idValue = Get-ObjectPropertyValue -Object $item -Names @("id", "model", "name")
        if ($idValue) {
            $ids.Add([string]$idValue) | Out-Null
        }
    }
    return @($ids)
}

function Resolve-ModelId {
    param(
        [string]$DesiredModelId,
        [string[]]$AvailableModelIds
    )
    if ($AvailableModelIds -contains $DesiredModelId) {
        return $DesiredModelId
    }
    $withoutLatest = $DesiredModelId -replace ":latest$", ""
    if ($AvailableModelIds -contains $withoutLatest) {
        return $withoutLatest
    }
    $withLatest = if ($DesiredModelId.EndsWith(":latest")) { $DesiredModelId } else { "$DesiredModelId`:latest" }
    if ($AvailableModelIds -contains $withLatest) {
        return $withLatest
    }
    return ""
}

function Invoke-SmokeChat {
    param(
        [string]$ModelId,
        [string]$Prompt,
        [string]$Token
    )
    $response = Invoke-OpenWebUIJson -Method "POST" -Path "/api/chat/completions" -Token $Token -Body @{
        model = $ModelId
        messages = @(
            @{ role = "user"; content = $Prompt }
        )
        stream = $false
        max_tokens = 600
        temperature = 0.2
    }
    return (Get-ChatText $response)
}

if (-not (Test-Path -LiteralPath $KnowledgeDir)) {
    throw "Knowledge directory not found: $KnowledgeDir"
}

$localMarkdownFiles = @(Get-ChildItem -LiteralPath $KnowledgeDir -Filter "*.md" -File | Sort-Object Name)
if ($localMarkdownFiles.Count -lt 1) {
    throw "No Markdown files found in $KnowledgeDir"
}

New-Item -ItemType Directory -Force -Path $ReportDir | Out-Null

$providerPrecheck = [pscustomobject]@{
    host_ollama = "skipped"
    container_ollama = "skipped"
    ollama_host_url = $OllamaHostUrl
    container_ollama_url = $ContainerOllamaUrl
}
if (-not $SkipProviderPrecheck) {
    Write-Host "Checking Ollama provider connectivity before upload..."
    $providerPrecheck = Assert-ProviderPrecheck
    Write-Host "Provider precheck passed."
} else {
    Write-Host "Provider precheck skipped by parameter."
}

$apiKey = [Environment]::GetEnvironmentVariable("OPENWEBUI_API_KEY", "Process")
$password = [Environment]::GetEnvironmentVariable("OPENWEBUI_ADMIN_PASSWORD", "Process")
$requestedAuthMode = $AuthMode
$authModeUsed = ""
$token = ""

if ($requestedAuthMode -eq "ApiKey" -or ($requestedAuthMode -eq "Auto" -and -not [string]::IsNullOrWhiteSpace($apiKey))) {
    if ([string]::IsNullOrWhiteSpace($apiKey)) {
        throw "AuthMode ApiKey requires OPENWEBUI_API_KEY in the current process environment."
    }

    Write-Host "Validating OPENWEBUI_API_KEY from current process..."
    $apiKeyProbe = Test-OpenWebUIAuthToken -Token ([string]$apiKey) -ProbeKnowledgeName $KnowledgeName
    if ($apiKeyProbe.ok) {
        $token = [string]$apiKey
        $authModeUsed = "api_key"
        Write-Host "OPENWEBUI_API_KEY accepted."
    } elseif ($apiKeyProbe.unauthorized) {
        Write-Host "OPENWEBUI_API_KEY was rejected with 401 Unauthorized. Do not use your login password as an API key."
        if ($requestedAuthMode -eq "ApiKey") {
            throw "Invalid Open WebUI API key. Generate a real API key in Open WebUI settings, or rerun with -AuthMode Password and OPENWEBUI_ADMIN_PASSWORD."
        }
        if ([string]::IsNullOrWhiteSpace($password)) {
            throw "Invalid OPENWEBUI_API_KEY and no OPENWEBUI_ADMIN_PASSWORD fallback is set. Generate a real API key, or set OPENWEBUI_ADMIN_PASSWORD and rerun."
        }
        Write-Host "Falling back to OPENWEBUI_ADMIN_PASSWORD because AuthMode is Auto."
    } else {
        throw "OPENWEBUI_API_KEY validation failed before upload. $($apiKeyProbe.error)"
    }
}

if ([string]::IsNullOrWhiteSpace($token) -and ($requestedAuthMode -eq "Password" -or $requestedAuthMode -eq "Auto")) {
    if ([string]::IsNullOrWhiteSpace($password)) {
        throw "AuthMode $requestedAuthMode requires OPENWEBUI_ADMIN_PASSWORD, unless a valid OPENWEBUI_API_KEY is provided."
    }

    $authModeUsed = "password_signin"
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
}

if ([string]::IsNullOrWhiteSpace($token)) {
    throw "Authentication did not produce an Open WebUI token. Use -AuthMode Password with OPENWEBUI_ADMIN_PASSWORD, or -AuthMode ApiKey with a real Open WebUI API key."
}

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
        description = "Novel creation knowledge v3: public-domain craft notes, webnovel retention, suspense plotting, character psychology, scene training, local model prompt playbook, and quality gates."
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
    $existingName = Get-KnowledgeFileName $existingFile
    if ($existingName) {
        $existingFileNames[$existingName] = $true
    }
}

$uploaded = New-Object System.Collections.Generic.List[object]
$skipped = New-Object System.Collections.Generic.List[string]
foreach ($file in $localMarkdownFiles) {
    if ($existingFileNames.ContainsKey($file.Name)) {
        Write-Host "Skipping existing Knowledge file $($file.Name)"
        $skipped.Add($file.Name) | Out-Null
        continue
    }

    Write-Host "Uploading $($file.Name)"
    $uploadResult = Invoke-OpenWebUIUpload -FilePath $file.FullName -Token $token
    $fileId = [string](Get-ObjectPropertyValue -Object $uploadResult -Names @("id", "file_id"))
    if ([string]::IsNullOrWhiteSpace($fileId)) {
        throw "Upload did not return file id for $($file.Name)"
    }

    $processingStatus = Wait-OpenWebUIFileProcessing -FileId $fileId -Token $token
    Write-Host "Adding $($file.Name) to Knowledge after status=$processingStatus"
    Add-FileToKnowledge -KnowledgeId $knowledgeId -FileId $fileId -Token $token | Out-Null

    $uploaded.Add([pscustomobject]@{
        local_name = $file.Name
        file_id = $fileId
        process_status = $processingStatus
        added_to_knowledge = $true
    }) | Out-Null
}

Start-Sleep -Seconds 2
$knowledgeFileItems = @(Get-KnowledgeFileItems -KnowledgeId $knowledgeId -Token $token)
$knowledgeFileCount = @($knowledgeFileItems).Count
Write-Host "Knowledge file count: $knowledgeFileCount"

$modelIds = @(
    "novel-master-editor:latest",
    "novel-architect:latest",
    "novel-character-architect:latest",
    "novel-opening-doctor:latest",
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

$availableModelIds = @()
$resolvedSmokeModels = @{}
$smokePrecheckError = ""
try {
    $availableModelIds = @(Get-AvailableModelIds -Token $token)
    foreach ($modelId in $modelIds) {
        $resolvedSmokeModels[$modelId] = Resolve-ModelId -DesiredModelId $modelId -AvailableModelIds $availableModelIds
    }
} catch {
    $smokePrecheckError = $_.Exception.Message
}

$masterText = ""
$openingText = ""
$characterText = ""
$reviewerText = ""
$smokeSkippedReason = ""

if ($smokePrecheckError) {
    $smokeSkippedReason = "Could not query /api/models. $smokePrecheckError"
} elseif ([string]::IsNullOrWhiteSpace($resolvedSmokeModels["novel-master-editor:latest"])) {
    $smokeSkippedReason = "novel-master-editor is not visible in /api/models. Fix Open WebUI provider/Ollama connection before smoke tests."
} else {
    Write-Host "Running master editor smoke test..."
    $masterText = Invoke-SmokeChat -ModelId $resolvedSmokeModels["novel-master-editor:latest"] -Token $token -Prompt @"
Use the bound novel_creation_knowledge_v3. A local dark suspense project has a readable but weak first chapter: readers say it is slow, confusing, and they do not know what the book is about. Decide the next agent to call and the single highest priority fix. Do not write prose.
"@

    if (-not [string]::IsNullOrWhiteSpace($resolvedSmokeModels["novel-opening-doctor:latest"])) {
        Write-Host "Running opening doctor smoke test..."
        $openingText = Invoke-SmokeChat -ModelId $resolvedSmokeModels["novel-opening-doctor:latest"] -Token $token -Prompt @"
Use novel_creation_knowledge_v3. Diagnose this weak opening: The city had many rules. The system was old. Many people feared it. Then the protagonist thought about history for six pages before anything happened. Return why readers feel it is slow and one fix.
"@
    }

    if (-not [string]::IsNullOrWhiteSpace($resolvedSmokeModels["novel-character-architect:latest"])) {
        Write-Host "Running character architect smoke test..."
        $characterText = Invoke-SmokeChat -ModelId $resolvedSmokeModels["novel-character-architect:latest"] -Token $token -Prompt @"
Use novel_creation_knowledge_v3. For a dark suspense novel, create one supporting character audit template. It must include desire, fear, false belief, pressure reaction, relationship tension, and change node. Do not write fiction.
"@
    }

    if (-not [string]::IsNullOrWhiteSpace($resolvedSmokeModels["novel-reviewer:latest"])) {
        Write-Host "Running reviewer smoke test..."
        $reviewerText = Invoke-SmokeChat -ModelId $resolvedSmokeModels["novel-reviewer:latest"] -Token $token -Prompt @"
Use the bound novel_creation_knowledge_v3 and review this test chapter plan.

Plan: The protagonist receives an anonymous message, immediately guesses the murderer, calls the police, and the case is solved by coincidence. No personal cost, no false lead, no changed relationship, no unresolved question.

Return: scores from 1 to 5 for plot progress, character consistency, suspense tension, chapter function, prose direction, boundary compliance; list structure problems, anti-cliche judgment, and exactly one revision item for the next pass.
"@
    }
}

$timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
$reportPath = Join-Path $ReportDir "OpenWebUI_knowledge_v3_api_upload_$timestamp.md"
$allBound = -not (@($modelResults | Where-Object { -not $_.knowledge_bound }).Count -gt 0)
$expectedMd = $localMarkdownFiles.Count
$knowledgeFileThresholdMet = ($knowledgeFileCount -ge $expectedMd)
$smokeResponsesPresent = ([bool]$masterText -and [bool]$openingText -and [bool]$characterText -and [bool]$reviewerText)
$resultStatus = if ($knowledgeFileThresholdMet -and $allBound -and $smokeResponsesPresent) {
    "PASS"
} elseif ($knowledgeFileThresholdMet -and $allBound -and $smokeSkippedReason) {
    "KNOWLEDGE_READY_MODEL_PROVIDER_CHECK_NEEDED"
} else {
    "CHECK_NEEDED"
}

$report = New-Object System.Collections.Generic.List[string]
$report.Add("# Open WebUI Knowledge v3 Upload Report")
$report.Add("")
$report.Add("Generated: $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')")
$report.Add("")
$report.Add("## Scope")
$report.Add("")
$report.Add("- Base URL: $BaseUrl")
$report.Add("- Requested auth mode: $requestedAuthMode")
$report.Add("- Auth mode used: $authModeUsed")
$report.Add("- Admin email: $AdminEmail")
$report.Add("- Knowledge name: $KnowledgeName")
$report.Add("- Knowledge ID: $knowledgeId")
$report.Add("- Local Markdown files: $expectedMd")
$report.Add("- Knowledge files visible by API: $knowledgeFileCount")
$report.Add("- Password/API key/token stored in report: no")
$report.Add("")
$report.Add("## Provider Precheck")
$report.Add("")
$report.Add("- Host Ollama URL: $($providerPrecheck.ollama_host_url)")
$report.Add("- Host Ollama: $($providerPrecheck.host_ollama)")
$report.Add("- Container Ollama URL: $($providerPrecheck.container_ollama_url)")
$report.Add("- Container Ollama: $($providerPrecheck.container_ollama)")
$report.Add("")
$report.Add("## Uploaded And Added Markdown")
$report.Add("")
foreach ($item in $uploaded) {
    $report.Add("- $($item.local_name) -> file_id=$($item.file_id), process_status=$($item.process_status), added_to_knowledge=$($item.added_to_knowledge)")
}
if ($skipped.Count -gt 0) {
    $report.Add("")
    $report.Add("## Skipped Existing Knowledge Markdown")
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
$report.Add("## /api/models Precheck")
$report.Add("")
$report.Add("- Available model count: $($availableModelIds.Count)")
foreach ($modelId in $modelIds) {
    $resolved = [string]$resolvedSmokeModels[$modelId]
    $report.Add("- $modelId -> $resolved")
}
if ($smokeSkippedReason) {
    $report.Add("- Smoke skipped reason: $smokeSkippedReason")
}
$report.Add("")
$report.Add("## Smoke Test Summary")
$report.Add("")
$report.Add("### novel-master-editor")
$report.Add("")
$report.Add(($masterText.Trim()))
$report.Add("")
$report.Add("### novel-opening-doctor")
$report.Add("")
$report.Add(($openingText.Trim()))
$report.Add("")
$report.Add("### novel-character-architect")
$report.Add("")
$report.Add(($characterText.Trim()))
$report.Add("")
$report.Add("### novel-reviewer")
$report.Add("")
$report.Add(($reviewerText.Trim()))
$report.Add("")
$report.Add("## Result")
$report.Add("")
$report.Add("- Status: $resultStatus")
$report.Add("- Knowledge file threshold met: $knowledgeFileThresholdMet")
$report.Add("- All model bindings verified: $allBound")
$report.Add("- Master editor response present: $([bool]$masterText)")
$report.Add("- Opening doctor response present: $([bool]$openingText)")
$report.Add("- Character architect response present: $([bool]$characterText)")
$report.Add("- Reviewer response present: $([bool]$reviewerText)")

$report | Set-Content -LiteralPath $reportPath -Encoding UTF8

Write-Host "REPORT_PATH=$reportPath"
Write-Host "RESULT_STATUS=$resultStatus"
Write-Host "LOCAL_MARKDOWN_COUNT=$expectedMd"
Write-Host "KNOWLEDGE_FILE_COUNT=$knowledgeFileCount"
Write-Host "ALL_MODEL_BINDINGS_VERIFIED=$allBound"
if ($smokeSkippedReason) {
    Write-Host "SMOKE_SKIPPED_REASON=$smokeSkippedReason"
}

if (-not $knowledgeFileThresholdMet -or -not $allBound) {
    exit 1
}
if ($smokeSkippedReason) {
    exit 2
}
if (-not $smokeResponsesPresent) {
    exit 3
}
