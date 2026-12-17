[CmdletBinding(DefaultParameterSetName="Full")]
param(
  [string]$Root,
  [Parameter(ParameterSetName="Full")][switch]$RequireClean,
  [Parameter(ParameterSetName="Full")][switch]$IncludePytest,
  [Parameter(ParameterSetName="Preflight")][switch]$PrivacyOnly
)

$ErrorActionPreference = "Stop"

# Windows PowerShell 5.1 can bind script parameters before PSScriptRoot is set.
try {
  if (-not $PSBoundParameters.ContainsKey("Root")) {
    $Root = Split-Path -Parent $PSScriptRoot
  }
  if ((Get-Item -LiteralPath $Root -Force).Attributes -band [IO.FileAttributes]::ReparsePoint) {
    throw "Invalid root"
  }
  $rootPath = (Resolve-Path -LiteralPath $Root).Path
  if (-not (Test-Path -LiteralPath $rootPath -PathType Container)) { throw "Invalid root" }
} catch {
  [Console]::Error.WriteLine("Cannot resolve the source directory.")
  exit 1
}
$oldPythonDontWriteBytecode = $env:PYTHONDONTWRITEBYTECODE
$oldArchiveRequirement = $env:AISP_REQUIRE_ARCHIVE_TEST
$env:PYTHONDONTWRITEBYTECODE = "1"
$env:AISP_REQUIRE_ARCHIVE_TEST = "1"

function Invoke-Checked([string]$Label, [scriptblock]$Command, [switch]$LocalCheck) {
  Write-Host "==> $Label"
  # Windows PowerShell treats even successful native stderr as a PowerShell error.
  # Preserve Stop for local checks. Native checks must actually set an exit code.
  if ($LocalCheck) {
    $global:LASTEXITCODE = 0
  } else {
    $global:LASTEXITCODE = -1
    if ($PSVersionTable.PSVersion.Major -eq 5) { $ErrorActionPreference = "Continue" }
  }
  # Child output can contain input data, absolute paths or command arguments.
  # Keep the step name and exit status. Rerun the individual check privately for details.
  & $Command *> $null
  if ($LASTEXITCODE -ne 0) {
    throw "$Label failed with exit code $LASTEXITCODE"
  }
}

function Invoke-JsonSyntaxCheck {
  Get-ChildItem -LiteralPath $rootPath -Recurse -Force -File -Filter "*.json" |
    Where-Object {
      $rel = $_.FullName.Substring($rootPath.Length + 1)
      -not ($rel -split '[\\/]' | Where-Object { $_ -eq ".git" })
    } |
    ForEach-Object {
      try {
        Get-Content -LiteralPath $_.FullName -Raw -Encoding UTF8 | ConvertFrom-Json | Out-Null
      } catch {
        throw "Invalid JSON in source tree (content withheld)."
      }
    }
  Write-Host "json syntax ok"
}

function Assert-NoForbiddenResidue {
  $names = @(
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    ".execution_cache",
    ".soulrun_cache",
    ".evolution_snapshot",
    ".version_history",
    ".idea",
    ".vscode",
    "htmlcov",
    "site",
    "build",
    "dist"
  )
  $residue = @(Get-ChildItem -LiteralPath $rootPath -Recurse -Force |
    Where-Object {
      $rel = $_.FullName.Substring($rootPath.Length + 1)
      ($rel -split '[\\/]')[0] -ne ".git" -and (
        ($_.PSIsContainer -and ($names -contains $_.Name -or $_.Name -like "*.egg-info")) -or
        (-not $_.PSIsContainer -and $_.Extension -in @(".pyc", ".pyo"))
      )
    })
  if ($residue.Count) {
    throw "Forbidden generated residue count: $($residue.Count)"
  }
  Write-Host "No forbidden generated residue found."
}

function Assert-NoPrivatePathLeak {
  $patterns = @(
    @{ Label = "Windows user profile path"; Value = ("C:" + [char]92 + "Users" + [char]92) },
    @{ Label = "Windows user profile path with forward slashes"; Value = ("C:" + [char]47 + "Users" + [char]47) },
    @{ Label = "local D-drive absolute path"; Value = ("D:" + [char]92) },
    @{ Label = "local D-drive absolute path with forward slash"; Value = ("D:" + [char]47) },
    @{ Label = "private key marker"; Value = ("BEGIN " + "PRIVATE KEY") },
    @{ Label = "encrypted private key marker"; Value = ("BEGIN " + "ENCRYPTED " + "PRIVATE KEY") },
    @{ Label = "RSA private key marker"; Value = ("BEGIN " + "RSA " + "PRIVATE KEY") },
    @{ Label = "EC private key marker"; Value = ("BEGIN " + "EC " + "PRIVATE KEY") },
    @{ Label = "DSA private key marker"; Value = ("BEGIN " + "DSA " + "PRIVATE KEY") },
    @{ Label = "OpenSSH private key marker"; Value = ("BEGIN " + "OPENSSH " + "PRIVATE KEY") }
  )
  # Inspect the actual tree, including ignored files. Never echo filenames or input.
  $privateDirs = @(".env.example", ".secrets", ".ssh", ".aws", ".gnupg", ".kube", ".docker",
                   ".soulrun_cache", ".execution_cache", ".evolution_snapshot", ".version_history",
                   "aisp-demo-run", ".venv", "env", "venv")
  $privateNames = @(".env", ".envrc", ".pypirc", ".npmrc", ".netrc", "_netrc", ".git-credentials",
                    "credentials.json", "secrets.json", "secrets.yaml", "secrets.yml", "settings.local.json",
                    ".credentials.json", "credentials.yaml", "credentials.yml", "secrets.toml",
                    ".pgpass", ".my.cnf", "pip.conf", "pip.ini", ".claude.json",
                    ".DS_Store", "Thumbs.db", "desktop.ini", "coverage.xml", ".coverage",
                    "private.pem", "id_rsa", "id_dsa", "id_ecdsa", "id_ecdsa_sk", "id_ed25519", "id_ed25519_sk")
  $suffix = '\.(?:env|key|ppk|p12|pfx|har|jks|keystore|kdbx|private\.pem|log(?:\..*)?|bak|orig|swp|swo)$|~$'
  $profile = '(?i)(?:\b[a-z]:[\\/]+users[\\/]+|(?:file://|(?<![\w:/]))/(?:home|Users)/)[^\\/\s]+'
  # Match high-signal forms in any text file, including reviewed template names.
  # Bound the patterns and withhold the match, path and surrounding input.
  # Exempt only a complete Python environment lookup with no literal default.
  # Scan a quoted fallback as a value, just like a direct assignment.
  $space = '[ \t]{0,16}'
  $envKey = '(?:"[a-z_]\w{0,127}"|''[a-z_]\w{0,127}'')'
  $envCall = 'os\.(?:environ\.get|getenv)\(' + $space + $envKey + $space
  $envRead = '(?:' + $envCall + '(?:,' + $space + 'None' + $space + ')?\)|os\.environ\[' + $space + $envKey + $space + '\])' + $space + '(?=[#;\r\n]|$)'
  $placeholder = '(?:your[_-](?:api[_-]?key|token|password|secret)(?:[_-]here)?|replace[_-]me|example[_-]value)'
  $sensitive = [regex]::new((
    '(?i)(?:/mnt/[a-z]/[u]sers/|https?://[^/\s@?#<>"'']{1,512}@' +
    '|\b(?:bearer|authorization\s*:\s*basic)[ \t]+[a-z0-9._~+/-]{12,}' +
    '|\b(?:gh[pousr]_[a-z0-9]{32,}|github_pat_[a-z0-9_]{40,}|sk-(?:proj-)?[a-z0-9_-]{24,})' +
    '|(?:^|[^\w])(?:[\w-]{0,64}[_-])?(?:api[_-]?key|(?:access|refresh|auth|bot|api|secret)[_-]?token|token|client[_-]?secret|secret[_-]?key|password)' +
    '["'']?' + $space + '[:=]' + $space + '(?!' + $envRead + ')' +
    # Once a fallback is present, do not backtrack and match the call name.
    '(?>(?:' + $envCall + ',' + $space + ')?)' +
    # Check the first twelve characters, including punctuation and quoted spaces.
    '(?:"(?!' + $placeholder + '")(?:\\[^\r\n]|[^"\\\r\n]){12}' +
    '|''(?!' + $placeholder + ''')(?:\\[^\r\n]|[^''\\\r\n]){12}' +
    '|(?!' + $placeholder + '(?=[\s"'',;}]|$))[^\s"'']{12}))'
  ), [Text.RegularExpressions.RegexOptions]::CultureInvariant, [TimeSpan]::FromSeconds(2))
  $hits = 0
  $pending = [Collections.Generic.Stack[string]]::new()
  $pending.Push($rootPath)
  while ($pending.Count) {
    $dir = $pending.Pop()
    try {
      $items = @(Get-ChildItem -LiteralPath $dir -Force -ErrorAction Stop)
    } catch {
      throw "Privacy scan could not read a source directory."
    }
    foreach ($item in $items) {
      $name = $item.Name
      if ($dir -eq $rootPath -and $name -eq ".git") { continue }
      if ($item.Attributes -band [IO.FileAttributes]::ReparsePoint) {
        throw "Privacy scan requires a source tree without links."
      }
      $parent = [IO.Path]::GetFileName($dir)
      if ($name -eq ".git" -or $privateNames -contains $name -or $name -like ".coverage.*" -or
          ($parent -eq ".codex" -and $name -in @("auth.json", "history.jsonl", "sessions", "archived_sessions")) -or
          ($parent -eq ".claude" -and $name -eq "history.jsonl") -or
          ($parent -eq ".claude" -and $name -eq "projects" -and $item.PSIsContainer) -or
          ($name -like ".env.*" -and $name -cne ".env.example") -or
          $name -match $suffix -or ($item.PSIsContainer -and $privateDirs -contains $name)) {
        throw "Private file or directory name found in source tree."
      }
      if ($item.PSIsContainer) {
        $pending.Push($item.FullName)
        continue
      }
      if ($item.Length -ge 5MB) {
        throw "Privacy scan requires separate review of files at or above 5 MiB."
      }
      try {
        $text = [IO.File]::ReadAllText($item.FullName, [Text.UTF8Encoding]::new($false, $true))
      } catch {
        throw "Privacy scan could not read a source file as text."
      }
      if ($null -eq $text) { $text = "" }
      $text = $text.Replace('\/', '/')
      try {
        $hasSensitiveText = $sensitive.IsMatch($text)
      } catch {
        throw "Privacy scan could not check a source file."
      }
      if ($hasSensitiveText -or $text -match $profile -or $text.IndexOf([char]0) -ge 0) {
        $hits++
        continue
      }
      foreach ($pattern in $patterns) {
        if ($text.IndexOf($pattern.Value, [System.StringComparison]::OrdinalIgnoreCase) -ge 0) {
          $hits++
          break
        }
      }
    }
  }
  if ($hits) {
    throw "Potential private path/key leak found: $hits file(s) require local review."
  }
  Write-Host "Source privacy preflight passed."
}

function Assert-NoForbiddenAiapFiles {
  $names = @("AIAP.md", "agent_card.json", "quality_baseline.json", "main.aisop.json", "node_engine.aisop.json")
  $found = @(Get-ChildItem -LiteralPath $rootPath -Recurse -Force -File |
    Where-Object {
      $rel = $_.FullName.Substring($rootPath.Length + 1)
      -not ($rel -split '[\\/]' | Where-Object { $_ -eq ".git" }) -and
      $names -contains $_.Name
    })
  if ($found.Count) {
    throw "Forbidden AIAP-structure file count: $($found.Count)"
  }
  Write-Host "No forbidden AIAP-structure files found."
}

function Assert-CleanWorkingTree {
  $status = @(git status --porcelain=v1 --untracked-files=all)
  if ($LASTEXITCODE -ne 0) {
    throw "git status failed with exit code $LASTEXITCODE"
  }
  if ($status.Count) {
    throw "Working tree is not clean. Inspect it locally."
  }
  Write-Host "Working tree is clean."
}

Push-Location $rootPath
try {
  # Keep the privacy gate ahead of parsers, project imports and debug output.
  Assert-NoPrivatePathLeak
  Assert-NoForbiddenResidue
  Assert-NoForbiddenAiapFiles
  if ($PrivacyOnly) { return }
  Invoke-Checked "JSON syntax" { Invoke-JsonSyntaxCheck } -LocalCheck
  Invoke-Checked "unit tests" { python -B -m unittest discover -s tests }
  if ($IncludePytest) {
    Invoke-Checked "pytest tests" { python -B -m pytest -q -p no:cacheprovider }
  }
  Invoke-Checked "generated per-skill READMEs" { python -B tools/aisp_readme.py examples --check-all }
  Invoke-Checked "generated Agent Skills sidecars" { python -B tools/aisp_skill_md.py examples --check-all }
  Invoke-Checked "Agent Skills bridge validation" { python -B tools/aisp_validate_agent_skill_bridge.py examples/aisp --strict-readme }
  Invoke-Checked "example AISP directory validation" { python -B tools/aisp_validate.py examples/aisp }
  Invoke-Checked "JSON report output validation" { python -B tools/aisp_validate.py --json examples/aisp/yijing_aisp }
  Invoke-Checked "strict README validation" { python -B tools/aisp_validate.py --strict-readme examples/aisp }
  Invoke-Checked "stock hard tool-enforcement evidence" { python -B tools/aisp_validate.py --strict-tools --runtime-trace examples/aisp/stock_analysis_aisp/evals/runtime-traces/hard-pass.json examples/aisp/stock_analysis_aisp }
  Invoke-Checked "creator hard tool-enforcement evidence" { python -B tools/aisp_validate.py --strict-tools --runtime-trace examples/aisp/aisp_creator_evolution_aisp/evals/runtime-traces/hard-pass.json examples/aisp/aisp_creator_evolution_aisp }
  Invoke-Checked "runtime trace fixture" { python -B tools/aisp_check_runtime_trace.py examples/aisp/stock_analysis_aisp examples/aisp/stock_analysis_aisp/evals/runtime-traces/hard-pass.json }
  Invoke-Checked "creator runtime trace fixture" { python -B tools/aisp_check_runtime_trace.py examples/aisp/aisp_creator_evolution_aisp examples/aisp/aisp_creator_evolution_aisp/evals/runtime-traces/hard-pass.json }
  Invoke-Checked "provenance hashes" { python -B tools/aisp_hash.py --json examples/aisp/yijing_aisp }
  Invoke-Checked "generated AISP index" { python -B examples/aisp/aisp_list.py --check }
  Invoke-Checked "docs command synchronization" { python -B tools/check_doc_sync.py --root . }
  Invoke-Checked "local Markdown links" { python -B tools/check_markdown_links.py --root . }
  Invoke-Checked "whitespace errors" { git diff --check > $null }

  # Tests and generators can leave new files after the initial preflight.
  Assert-NoPrivatePathLeak
  Assert-NoForbiddenResidue
  Assert-NoForbiddenAiapFiles

  if ($RequireClean) {
    Invoke-Checked "clean working tree" { Assert-CleanWorkingTree } -LocalCheck
  }

  Write-Host "AISP release check passed."
} catch {
  # Do not let PowerShell append a local script path or failing input to reports.
  $message = $_.Exception.Message
  if ($message -match '^(Privacy scan |Private file |Potential private path/|Forbidden |Invalid JSON in source tree|Working tree is not clean)') {
    [Console]::Error.WriteLine($message)
  } else {
    [Console]::Error.WriteLine("Release check failed. Inspect the last step locally.")
  }
  exit 1
} finally {
  Pop-Location
  if ($null -eq $oldArchiveRequirement) {
    Remove-Item Env:AISP_REQUIRE_ARCHIVE_TEST -ErrorAction SilentlyContinue
  } else {
    $env:AISP_REQUIRE_ARCHIVE_TEST = $oldArchiveRequirement
  }
  if ($null -eq $oldPythonDontWriteBytecode) {
    Remove-Item Env:PYTHONDONTWRITEBYTECODE -ErrorAction SilentlyContinue
  } else {
    $env:PYTHONDONTWRITEBYTECODE = $oldPythonDontWriteBytecode
  }
}
