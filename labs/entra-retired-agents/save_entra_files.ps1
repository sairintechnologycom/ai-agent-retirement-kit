<#
Saves what entra_retired.py needs from Microsoft Entra into a folder.

    ./save_entra_files.ps1 -Folder entra-files

It signs you in to Microsoft Graph with read-only permissions and only sends GET requests.
It changes nothing in Entra and sends nothing anywhere else. The files name your agents and the
people who retired them, so keep the folder private and out of source control.

Needs: Install-Module Microsoft.Graph.Authentication -Scope CurrentUser
#>
param(
    [string]$Folder = 'entra-files',
    # Entra keeps logs for 30 days on P1 and P2, and 7 days on the free edition.
    [ValidateRange(1, 30)][int]$Days = 30,
    # Your tenant's ID or domain. Needed if you sign in with a personal Microsoft account.
    [string]$TenantId
)

$ErrorActionPreference = 'Stop'
$graph = 'https://graph.microsoft.com'
$now = [datetime]::UtcNow
$agentTypes = 'agenticAppInstance'

function Format-Time($value) {
    if ($null -eq $value -or "$value" -eq '') { return $null }
    if ($value -is [datetime]) {
        return $value.ToUniversalTime().ToString("yyyy-MM-dd'T'HH:mm:ss'Z'", [cultureinfo]::InvariantCulture)
    }
    return "$value"
}

function Get-Pages([string]$Uri) {
    $items = New-Object System.Collections.ArrayList
    while ($Uri) {
        $page = Invoke-MgGraphRequest -Method GET -Uri $Uri -OutputType PSObject -Headers @{ Prefer = 'include-unknown-enum-members' }
        foreach ($item in $page.value) { [void]$items.Add($item) }
        $Uri = $page.'@odata.nextLink'
    }
    return , $items.ToArray()
}

function Get-Logs([string]$Log, [string]$Filter) {
    return , (Get-Pages "$graph/beta/auditLogs/${Log}?`$filter=$([uri]::EscapeDataString($Filter))")
}

function Save-File([string]$Name, $Content) {
    $Content | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $Folder $Name) -Encoding utf8
    Write-Host "Saved $Name"
}

function Select-Agent($item) {
    [ordered]@{
        id          = $item.id
        name        = $item.displayName
        blueprintId = $item.agentIdentityBlueprintId
        createdAt   = Format-Time $item.createdDateTime
        deletedAt   = Format-Time $item.deletedDateTime
        enabled     = $item.accountEnabled
    }
}

if (-not (Get-Command Invoke-MgGraphRequest -ErrorAction SilentlyContinue)) {
    throw 'Run this first: Install-Module Microsoft.Graph.Authentication -Scope CurrentUser'
}
if ((Test-Path -LiteralPath $Folder) -and (Get-ChildItem -LiteralPath $Folder -Force | Select-Object -First 1)) {
    throw "The folder '$Folder' already has files in it. Choose a new folder, so old and new results don't mix."
}
[void](New-Item -ItemType Directory -Force -Path $Folder)
$tenant = @{}
if ($TenantId) { $tenant.TenantId = $TenantId }
# Process: the sign-in is forgotten when PowerShell closes, not saved on this computer.
Connect-MgGraph @tenant -ContextScope Process -NoWelcome -Scopes 'AgentIdentity.Read.All', 'Application.Read.All', 'AuditLog.Read.All' | Out-Null

$logsFrom = Format-Time $now.AddDays(-$Days)
Save-File 'about.json' ([ordered]@{ format = 'entra-files/1'; savedAt = Format-Time $now; logsFrom = $logsFrom })
$known = @{}      # every agent found
$retired = @{}    # deleted or disabled, so worth checking for sign-ins
$appIds = @{}

# A file is saved only if everything in it was read. A missing file is reported as unknown.
try {
    $all = Get-Pages "$graph/v1.0/directory/deletedItems/microsoft.graph.servicePrincipal?`$top=999"
    $agents = @($all | Where-Object { $_.'@odata.type' -eq '#microsoft.graph.agentIdentity' -or $_.servicePrincipalType -eq 'ServiceIdentity' })
    foreach ($agent in $agents) { $known[$agent.id] = $true; $retired[$agent.id] = $true; $appIds[$agent.id] = $agent.appId }
    Save-File 'deleted.json' ([ordered]@{ agents = @($agents | ForEach-Object { Select-Agent $_ }); otherApps = $all.Count - $agents.Count })
} catch { Write-Warning "Deleted agents were not saved: $($_.Exception.Message)" }

try {
    # Entra leaves appId empty in this list unless it is asked for by name.
    $agents = Get-Pages "$graph/v1.0/servicePrincipals/microsoft.graph.agentIdentity?`$select=id,appId,displayName,agentIdentityBlueprintId,createdDateTime,accountEnabled"
    foreach ($agent in $agents) {
        $known[$agent.id] = $true
        $appIds[$agent.id] = $agent.appId
        if ($agent.accountEnabled -eq $false) { $retired[$agent.id] = $true }
    }
    Save-File 'current.json' ([ordered]@{ agents = @($agents | ForEach-Object { Select-Agent $_ }) })
} catch { Write-Warning "Current agents were not saved: $($_.Exception.Message)" }

try {
    $events = @()
    # Microsoft's pages disagree on whether a deletion is called "Remove" or "Delete".
    foreach ($name in 'Remove', 'Delete', 'Hard delete', 'Restore', 'Update') {
        foreach ($entry in (Get-Logs 'directoryAudits' "activityDisplayName eq '$name service principal' and activityDateTime ge $logsFrom")) {
            $by = $entry.initiatedBy.user.userPrincipalName
            if (-not $by) { $by = $entry.initiatedBy.app.displayName }
            foreach ($target in $entry.targetResources) {
                if (-not $known[$target.id] -and $target.agentType -notin $agentTypes) { continue }
                $enabled = $null
                $change = $target.modifiedProperties | Where-Object { $_.displayName -eq 'AccountEnabled' } | Select-Object -First 1
                if ($change) { $enabled = "$($change.newValue)" -match 'true' }
                if ($name -eq 'Update' -and $null -eq $enabled) { continue }
                if ($name -in 'Remove', 'Delete', 'Hard delete') { $retired[$target.id] = $true }
                $events += [ordered]@{
                    agentId = $target.id; name = $target.displayName; action = $name.ToLowerInvariant()
                    enabled = $enabled; at = Format-Time $entry.activityDateTime; by = $by; result = "$($entry.result)"
                }
            }
        }
    }
    Save-File 'audit.json' ([ordered]@{ events = @($events) })
} catch { Write-Warning "Audit logs were not saved: $($_.Exception.Message)" }

# An agent can sign in as itself or for a user, so all four kinds of sign-in are checked.
# Sign-ins for a user are listed under the app ID, which can differ from the agent's own ID.
$signIns = @()
$checked = @()
foreach ($id in $retired.Keys) {
    try {
        $searches = @(@('servicePrincipal', 'servicePrincipalId', $id), @('managedIdentity', 'servicePrincipalId', $id))
        if ($appIds[$id]) {
            $searches += @(@('nonInteractiveUser', 'appId', $appIds[$id]), @('interactiveUser', 'appId', $appIds[$id]))
        }
        foreach ($search in $searches) {
            foreach ($entry in (Get-Logs 'signIns' "createdDateTime ge $logsFrom and signInEventTypes/any(t: t eq '$($search[0])') and $($search[1]) eq '$($search[2])'")) {
                # Kept even if a later search fails, so a sign-in that was found is never lost.
                $signIns += [ordered]@{
                    agentId = $id; at = Format-Time $entry.createdDateTime; kind = $search[0]
                    errorCode = $entry.status.errorCode; resource = $entry.resourceDisplayName
                }
            }
        }
        if ($appIds[$id]) { $checked += $id }
        else { Write-Warning "Entra gave no app ID for $id, so its sign-ins for users were not checked." }
    } catch { Write-Warning "Sign-ins for $id were not all saved: $($_.Exception.Message)" }
}
if ($checked.Count -lt $retired.Count) {
    Write-Warning 'Sign-in logs need an Entra ID P1 or P2 licence and a role such as Reports Reader. What was not checked is reported as UNKNOWN.'
}
Save-File 'signins.json' ([ordered]@{ checked = @($checked); signIns = @($signIns) })
Write-Host "`nNext: python3 entra_retired.py $Folder --csv retired-agents.csv"
