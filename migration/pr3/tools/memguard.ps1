# PR3: kill my prover processes (pv_glue / dbg_glue / plant) above 3 GB RAM; also one_* exes above 1 GB. Runs until killed.
while ($true) {
  Get-CimInstance Win32_Process -Filter "Name='python.exe'" | ? { $_.CommandLine -match 'pv_glue|dbg_glue|pr3\tools|pr3/tools' } | % {
    if ($_.WorkingSetSize -gt 3GB) { Stop-Process -Id $_.ProcessId -Force; Add-Content C:\Users\ilver\Desktop\AI\pr3\out\memguard.log "$(Get-Date) killed $($_.ProcessId) $([int]($_.WorkingSetSize/1MB)) MB $($_.CommandLine.Substring(0,[Math]::Min(200,$_.CommandLine.Length)))" } }
  Start-Sleep -Seconds 10
}
