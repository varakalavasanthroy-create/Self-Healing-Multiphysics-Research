from pathlib import Path
import subprocess
p=Path(__file__).with_name('export_paper_word.ps1')
# Native COM export as an inline command. No execution-policy or registry change.
script=p.read_text().replace('$PSScriptRoot',"'"+str(p.parent).replace("'","''")+"'")
subprocess.run(['powershell','-NoProfile','-Command',script],check=True)
