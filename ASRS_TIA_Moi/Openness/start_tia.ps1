# Mo TIA Portal voi project va cho den khi Openness thay project
$proj = "C:\Users\ADMIN\Desktop\uet\Ky 1 nam 4\SCADA\BTL\FactoryIO_Template_S7-1200_V15_V17\FactoryIO_Template_S7-1200_V15_V17.ap17"
if (-not (Get-Process Siemens.Automation.Portal -ErrorAction SilentlyContinue)) {
  Start-Process "D:\tiaportal_v17\Portal V17\Bin\Siemens.Automation.Portal.exe" -ArgumentList "-p `"$proj`""
}
for ($i=0; $i -lt 60; $i++) {
  Start-Sleep 8
  $o = & "$PSScriptRoot\AsrsHmiTool.exe" info 2>&1 | Out-String
  if ($o -match "HMI : HMI_RT_1") { "TIA san sang"; exit 0 }
}
"timeout"; exit 1
