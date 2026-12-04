[CmdletBinding()]
param(
    [string]$DatasetZip,
    [string]$AssignmentsZip,
    [string]$ReferenceOutputsZip,
    [string]$OutputDirectory = "reproduction_run"
)

$ErrorActionPreference = "Stop"

function Resolve-InputFile {
    param([string]$ProvidedPath, [string]$Prompt)

    $candidate = $ProvidedPath
    while ([string]::IsNullOrWhiteSpace($candidate) -or -not (Test-Path -LiteralPath $candidate -PathType Leaf)) {
        if (-not [string]::IsNullOrWhiteSpace($candidate)) {
            Write-Host "File not found: $candidate" -ForegroundColor Yellow
        }
        $candidate = Read-Host $Prompt
    }
    return (Resolve-Path -LiteralPath $candidate).Path
}

$PackageRoot = $PSScriptRoot
$Runner = Join-Path $PackageRoot "03_student_grouped_model_reconstruction\reproduce_student_grouped_models.py"

if (-not (Test-Path -LiteralPath $Runner -PathType Leaf)) {
    throw "Could not find the reproduction runner. Save this script in the root of the extracted research package. Expected: $Runner"
}

Write-Host "`n=== Educational AI benchmark reproduction ===" -ForegroundColor Cyan
Write-Host "Package root: $PackageRoot"

# Resolve the three input archives. The two supplementary archives are study-author
# reference materials and should be handled securely; do not redistribute them.
$DatasetZip = Resolve-InputFile -ProvidedPath $DatasetZip -Prompt "Enter full path to students-dataset.zip"
$AssignmentsZip = Resolve-InputFile -ProvidedPath $AssignmentsZip -Prompt "Enter full path to step7b_sensitive_exclusion_corrected_v2.zip"
$ReferenceOutputsZip = Resolve-InputFile -ProvidedPath $ReferenceOutputsZip -Prompt "Enter full path to step7b_resumable_reproduction_outputs.zip"

# Confirm the exact source archive used for the documented run.
$ExpectedDatasetHash = "8144c308a65f8c57a6d5ee00933a27beda329c78b0c053a63feed81952c91949"
$ActualDatasetHash = (Get-FileHash -LiteralPath $DatasetZip -Algorithm SHA256).Hash.ToLowerInvariant()
Write-Host "`nDataset archive SHA-256: $ActualDatasetHash"
if ($ActualDatasetHash -ne $ExpectedDatasetHash) {
    throw "The dataset ZIP does not match the archive used for the documented run. Expected $ExpectedDatasetHash. Stop and verify that you selected the correct Version 4 archive."
}

# Confirm each ZIP can be opened by the built-in .NET ZIP reader.
Add-Type -AssemblyName System.IO.Compression.FileSystem
foreach ($zip in @($DatasetZip, $AssignmentsZip, $ReferenceOutputsZip)) {
    $archive = [System.IO.Compression.ZipFile]::OpenRead($zip)
    try {
        if ($archive.Entries.Count -eq 0) { throw "ZIP archive is empty: $zip" }
        Write-Host ("ZIP OK: {0} ({1} entries)" -f (Split-Path $zip -Leaf), $archive.Entries.Count)
    }
    finally {
        $archive.Dispose()
    }
}

# Require Python 3.13. This is the Python minor version used by the documented
# reproduction. The package versions below reproduce the successful combined
# execution environment; they are NOT the exact two separately recorded pinned
# environments described in the paper/package.
$PyLauncher = Get-Command py -ErrorAction SilentlyContinue
if (-not $PyLauncher) {
    throw "The Windows Python launcher 'py' was not found. Install Python 3.13 from python.org and enable the Python Launcher, then reopen PowerShell."
}
& py -3.13 --version
if ($LASTEXITCODE -ne 0) {
    throw "Python 3.13 is not installed or is not available through 'py -3.13'."
}

$Venv = Join-Path $PackageRoot ".venv-reproduction"
if (-not (Test-Path -LiteralPath (Join-Path $Venv "Scripts\python.exe"))) {
    Write-Host "`nCreating isolated virtual environment..." -ForegroundColor Cyan
    & py -3.13 -m venv $Venv
    if ($LASTEXITCODE -ne 0) { throw "Could not create the virtual environment." }
}

$Python = Join-Path $Venv "Scripts\python.exe"
Write-Host "`nInstalling the documented combined-run dependencies..." -ForegroundColor Cyan
& $Python -m pip install --upgrade pip
if ($LASTEXITCODE -ne 0) { throw "pip upgrade failed. Check internet access and try again." }

& $Python -m pip install "numpy==2.3.5" "pandas==2.2.3" "scikit-learn==1.8.0" "matplotlib"
if ($LASTEXITCODE -ne 0) {
    throw "Dependency installation failed. Check internet access, then rerun this script. The virtual environment can be reused."
}

Write-Host "`nChecking installed versions..." -ForegroundColor Cyan
& $Python -c "import sys,numpy,pandas,sklearn,matplotlib; print('Python:',sys.version); print('NumPy:',numpy.__version__); print('pandas:',pandas.__version__); print('scikit-learn:',sklearn.__version__); print('matplotlib:',matplotlib.__version__)"
if ($LASTEXITCODE -ne 0) { throw "Version check failed." }

$Out = Join-Path $PackageRoot $OutputDirectory
$Work = Join-Path $Out "workspace"
New-Item -ItemType Directory -Force -Path $Out | Out-Null

Write-Host "`nStarting the complete reproduction. This may take a long time." -ForegroundColor Cyan
Write-Host "Output directory: $Out"
Write-Host "Do not delete the output directory if you need to resume an interrupted run."

$Arguments = @(
    $Runner,
    "--dataset-zip", $DatasetZip,
    "--assignments-zip", $AssignmentsZip,
    "--reference-outputs-zip", $ReferenceOutputsZip,
    "--out-dir", $Out,
    "--work-dir", $Work
)

& $Python @Arguments
$RunExitCode = $LASTEXITCODE

if ($RunExitCode -ne 0) {
    throw "Reproduction runner exited with code $RunExitCode. Inspect preprocessing_log.txt and the console output in this PowerShell window. Rerun with the same paths and output directory to resume where supported."
}

Write-Host "`n=== Reproduction command completed ===" -ForegroundColor Green
Write-Host "Review these outputs before making any scientific claims:"
Write-Host "  $Out\reproducibility_report.json"
Write-Host "  $Out\prepared_value_comparison.json"
Write-Host "  $Out\reference_comparison.json"
Write-Host "  $Out\run_summary.json"
Write-Host "`nThis run uses NumPy 2.3.5 / pandas 2.2.3 / scikit-learn 1.8.0. It does not establish execution in the exact separately recorded pinned environments."
