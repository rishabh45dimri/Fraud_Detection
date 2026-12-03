$os = Get-CimInstance Win32_OperatingSystem
Write-Output ("FreeMB: " + [math]::Round($os.FreePhysicalMemory/1024,0) + " / TotalMB: " + [math]::Round($os.TotalVisibleMemorySize/1024,0))
$procs = Get-Process python -ErrorAction SilentlyContinue
if ($null -eq $procs) { Write-Output "No python processes running." }
else {
  foreach ($p in $procs) {
    Write-Output ("PID " + $p.Id + " WS=" + [math]::Round($p.WorkingSet64/1MB,0) + "MB Priv=" + [math]::Round($p.PrivateMemorySize64/1MB,0) + "MB Started=" + $p.StartTime)
  }
}
