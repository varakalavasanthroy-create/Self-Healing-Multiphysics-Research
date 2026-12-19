# Local user handoff only. No login submission or password change is automated.
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
$taskPython = (Resolve-Path (Join-Path $PSScriptRoot '../../../../.venv/Scripts/python.exe')).Path
$taskCode = 'import sys;sys.path.insert(0,sys.argv[1]);from common import secrets;print(secrets()["N8N_OWNER_PASSWORD"])'
$taskPassword = $taskCode | & $taskPython - $PSScriptRoot
if ($LASTEXITCODE -ne 0 -or [string]::IsNullOrWhiteSpace($taskPassword)) { throw 'The saved local n8n password could not be opened.' }
$taskForm = New-Object System.Windows.Forms.Form
$taskForm.Text = 'SHC - local n8n sign-in handoff'
$taskForm.Size = New-Object System.Drawing.Size(600,280)
$taskForm.StartPosition = 'CenterScreen'
$taskForm.TopMost = $true
$taskLabel = New-Object System.Windows.Forms.Label
$taskLabel.Text = "Sign in yourself at http://127.0.0.1:5678/`r`nEmail: varakalavasanthroy@gmail.com`r`nThis is the existing local n8n password. It is not your Google password."
$taskLabel.Location = New-Object System.Drawing.Point(18,18)
$taskLabel.Size = New-Object System.Drawing.Size(550,66)
$taskBox = New-Object System.Windows.Forms.TextBox
$taskBox.Location = New-Object System.Drawing.Point(18,96)
$taskBox.Size = New-Object System.Drawing.Size(540,26)
$taskBox.ReadOnly = $true
$taskBox.UseSystemPasswordChar = $true
$taskBox.Text = $taskPassword
$taskShow = New-Object System.Windows.Forms.CheckBox
$taskShow.Text = 'Show locally'
$taskShow.Location = New-Object System.Drawing.Point(18,132)
$taskShow.Size = New-Object System.Drawing.Size(130,28)
$taskShow.Add_CheckedChanged({$taskBox.UseSystemPasswordChar = -not $taskShow.Checked})
$taskCopy = New-Object System.Windows.Forms.Button
$taskCopy.Text = 'Copy password'
$taskCopy.Location = New-Object System.Drawing.Point(180,132)
$taskCopy.Size = New-Object System.Drawing.Size(150,30)
$taskCopy.Add_Click({[System.Windows.Forms.Clipboard]::SetText($taskPassword)})
$taskClose = New-Object System.Windows.Forms.Button
$taskClose.Text = 'Close after sign-in'
$taskClose.Location = New-Object System.Drawing.Point(360,132)
$taskClose.Size = New-Object System.Drawing.Size(180,30)
$taskClose.Add_Click({$taskForm.Close()})
$taskNote = New-Object System.Windows.Forms.Label
$taskNote.Text = 'Do not paste passwords into chat. Complete account sign-in and Google consent yourself.'
$taskNote.Location = New-Object System.Drawing.Point(18,186)
$taskNote.Size = New-Object System.Drawing.Size(550,35)
$taskForm.Controls.AddRange(@($taskLabel,$taskBox,$taskShow,$taskCopy,$taskClose,$taskNote))
try { [void]$taskForm.ShowDialog() }
finally { $taskBox.Text = ''; $taskPassword = $null; $taskForm.Dispose() }
