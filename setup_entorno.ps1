<# 
===============================================================================
 Script: setup_entorno.ps1
 Autor: Carlos Rojo Rodriguez
 Descripción:
 Script de despliegue automático del entorno del proyecto del TFG "Sistema Semántico para la Gestión Sostenible de Inventarios de Productos Alimentarios Perecederos en PYMEs”
 Verifica dependencias, arranca Apache Jena Fuseki, crea el dataset,
 carga ontología y datos RDF, ejecuta una consulta SPARQL y lanza
 el panel visual desarrollado con Streamlit.
===============================================================================
#>

# =============================================================================
# CONFIGURACIÓN GENERAL
# =============================================================================

$BASE_DIR   = "C:\ejecutable_proyecto"
$LOG_DIR    = "$BASE_DIR\logs"
$FUSEKI_DIR = "$BASE_DIR\instaladores\fuseki\apache-jena-fuseki-5.6.0"

$DATASET_NAME = "inventario_sostenible_TFG"

$ONTOLOGY_FILE = "$BASE_DIR\ontology\inventario_final_TFG.owl"
$RDF_FILE      = "$BASE_DIR\rdf\inventario_data_new.ttl"
$SPARQL_FILE   = "$BASE_DIR\sparql\productos_caducan_7_dias.sparql"

$FUSEKI_URL  = "http://localhost:3030"
$DATASET_URL = "$FUSEKI_URL/$DATASET_NAME"

# =============================================================================
# LOGS
# =============================================================================

if (!(Test-Path $LOG_DIR)) {
    New-Item -ItemType Directory -Path $LOG_DIR | Out-Null
}

function Write-Log {
    param ([string]$Msg)
    $t = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    $line = "[$t] $Msg"
    Write-Host $line
    Add-Content "$LOG_DIR\setup.log" $line
}

Write-Log "Inicio del despliegue del entorno semántico"

# =============================================================================
# JAVA 17
# =============================================================================

Write-Log "Verificando Java 17..."

$javaExe = Get-ChildItem "C:\Program Files" -Recurse -Filter java.exe -ErrorAction SilentlyContinue |
           Where-Object { $_.FullName -match "jdk-17" } |
           Select-Object -First 1

if (-not $javaExe) {
    Write-Log "Instalando Java 17..."
    Start-Process "msiexec.exe" `
        -ArgumentList "/i `"$BASE_DIR\instaladores\java17\OpenJDK17U-jdk_x64_windows_hotspot_17.0.17_10.msi`" /quiet /norestart" `
        -Wait
    Start-Sleep -Seconds 5
    $javaExe = Get-ChildItem "C:\Program Files" -Recurse -Filter java.exe -ErrorAction SilentlyContinue |
               Where-Object { $_.FullName -match "jdk-17" } |
               Select-Object -First 1
}

if (-not $javaExe) { Write-Log "ERROR: Java no localizado"; exit 1 }

$env:JAVA_HOME = Split-Path (Split-Path $javaExe.FullName)
$env:Path = "$env:JAVA_HOME\bin;$env:Path"
Write-Log "Java operativo"

# =============================================================================
# PYTHON
# =============================================================================

Write-Log "Verificando Python..."

if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    Write-Log "Instalando Python..."
    Start-Process "$BASE_DIR\instaladores\python\python-3.14.2-amd64.exe" `
        -ArgumentList "/quiet InstallAllUsers=1 PrependPath=1" `
        -Wait
}

# =============================================================================
# DEPENDENCIAS PYTHON
# =============================================================================

Write-Log "Verificando dependencias Python..."

$pythonPackages = @(
    "streamlit",
    "SPARQLWrapper",
    "requests",
    "matplotlib"
)

foreach ($pkg in $pythonPackages) {
    python -c "import $pkg" 2>$null
    if ($LASTEXITCODE -ne 0) {
        Write-Log "Instalando paquete Python: $pkg"
        python -m pip install $pkg
    }
}

# =============================================================================
# FUSEKI
# =============================================================================

Write-Log "Arrancando Apache Jena Fuseki..."

Start-Process "$FUSEKI_DIR\fuseki-server.bat" -WorkingDirectory $FUSEKI_DIR
Start-Sleep -Seconds 15

Start-Process "$FUSEKI_URL"

# =============================================================================
# DATASET
# =============================================================================

Write-Log "Verificando dataset..."

$datasets = Invoke-RestMethod "$FUSEKI_URL/$/datasets" -Method Get

if ($datasets.datasets.name -notcontains $DATASET_NAME) {
    Invoke-RestMethod "$FUSEKI_URL/$/datasets" `
        -Method Post `
        -ContentType "application/x-www-form-urlencoded" `
        -Body @{ dbName = $DATASET_NAME; dbType = "tdb2" }
}

# =============================================================================
# CARGA OWL Y RDF
# =============================================================================

Invoke-RestMethod "$DATASET_URL/data" -Method Post -InFile $ONTOLOGY_FILE -ContentType "application/rdf+xml"
Invoke-RestMethod "$DATASET_URL/data" -Method Post -InFile $RDF_FILE -ContentType "text/turtle"

# =============================================================================
# CONSULTA SPARQL (REST + UI EJECUTADA)
# =============================================================================

Write-Log "Ejecutando consulta SPARQL..."

$query = Get-Content $SPARQL_FILE -Raw

Invoke-RestMethod "$DATASET_URL/query" `
    -Method Post `
    -ContentType "application/sparql-query" `
    -Body $query `
    -Headers @{ Accept = "application/sparql-results+json" } |
    ConvertTo-Json -Depth 6 |
    Out-File "$LOG_DIR\resultado_consulta.json"

# Codificar query para la UI
$encodedQuery = [System.Web.HttpUtility]::UrlEncode($query)

# Abrir Fuseki con la consulta YA EJECUTADA
$uiQueryUrl = "$FUSEKI_URL/#/dataset/$DATASET_NAME/query?query=$encodedQuery&execute=on"
Start-Process $uiQueryUrl

# =============================================================================
# STREAMLIT
# =============================================================================

Write-Log "Lanzando Streamlit..."

Start-Process "streamlit" `
    -ArgumentList "run `"$BASE_DIR\dashboard\app.py`" --server.headless true --browser.gatherUsageStats false" `
    -WorkingDirectory "$BASE_DIR\dashboard"

Start-Sleep -Seconds 5
Start-Process "http://localhost:8501"

Write-Log "Entorno desplegado correctamente"
