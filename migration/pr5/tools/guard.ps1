# PR5: keep MY project jobs (node/python/rustc/cargo/prover exes under Desktop\AI, not bd3) at Idle priority. Only lowers priority, never kills.
while ($true) {
  Get-CimInstance Win32_Process | ? { $_.CommandLine -and ($_.CommandLine -match 'Desktop\\AI|Desktop/AI') -and ($_.CommandLine -notmatch 'bd3') -and ($_.Name -match '^(node|python|rustc|cargo|clippy-driver|z3|one_.*|.*__.*)\.exe$') } | % {
    $x = Get-Process -Id $_.ProcessId -ErrorAction SilentlyContinue; if ($x) { try { if ($x.PriorityClass -ne 'Idle') { $x.PriorityClass = 'Idle' } } catch {} } }
  Start-Sleep -Seconds 10
}
