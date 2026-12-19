"""Extract verified LibreOffice MSI payload to a task-local renderer; no installation."""
import ctypes as c,_msi,subprocess,shutil
from pathlib import Path
MSI=Path('C:/Users/Admin/AppData/Local/Temp/WinGet/TheDocumentFoundation.LibreOffice.26.8.3.1/LibreOffice_26.8.3_Win_x86-64.msi')
O=Path(__file__).resolve().parent/'renderer';O.mkdir(exist_ok=True);raw=O/'cab';raw.mkdir(exist_ok=True)
db=_msi.OpenDatabase(str(MSI),_msi.MSIDBOPEN_READONLY)
def query(sql):
 v=db.OpenView(sql);v.Execute(None);rows=[]
 while (r:=v.Fetch()) is not None:rows.append([r.GetString(i) for i in range(1,r.GetFieldCount()+1)])
 return rows
dirs={k:(parent,name.split(':')[0].split('|')[-1]) for k,parent,name in query('SELECT `Directory`,`Directory_Parent`,`DefaultDir` FROM `Directory`')}
components=dict(query('SELECT `Component`,`Directory_` FROM `Component`'))
files=query('SELECT `File`,`Component_`,`FileName` FROM `File`')
lib=c.WinDLL('msi');h=c.c_uint();lib.MsiOpenDatabaseW.argtypes=[c.c_wchar_p,c.c_wchar_p,c.POINTER(c.c_uint)];assert lib.MsiOpenDatabaseW(str(MSI),None,c.byref(h))==0
lib.MsiDatabaseOpenViewW.argtypes=[c.c_uint,c.c_wchar_p,c.POINTER(c.c_uint)]
def folder(k):
 if not k or k not in dirs:return Path()
 parent,name=dirs[k];p=folder(parent)
 return p/(name if name not in ['.','SourceDir','TARGETDIR'] else '')
for cabinet, in query('SELECT `Cabinet` FROM `Media`'):
 name=cabinet.lstrip('#');view=c.c_uint();assert lib.MsiDatabaseOpenViewW(h,"SELECT `Data` FROM `_Streams` WHERE `Name`='"+name+"'",c.byref(view))==0
 assert lib.MsiViewExecute(view,0)==0;record=c.c_uint();assert lib.MsiViewFetch(view,c.byref(record))==0
 target=raw/name
 with target.open('wb') as f:
  while True:
   buf=c.create_string_buffer(1024*1024);size=c.c_uint(len(buf));assert lib.MsiRecordReadStream(record,1,buf,c.byref(size))==0
   if size.value==0:break
   f.write(buf.raw[:size.value])
 lib.MsiCloseHandle(record);lib.MsiCloseHandle(view)
 subprocess.run(['C:/Windows/System32/expand.exe','-F:*',str(target),str(raw)],check=True,stdout=subprocess.DEVNULL)
for fid,component,name in files:
 source=raw/fid
 if not source.exists():continue
 dest=(O/folder(components[component])/name.split('|')[-1]).resolve()
 if not dest.is_relative_to(O):raise ValueError('Unsafe MSI destination')
 dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,dest)
print('Renderer:',[str(p) for p in O.rglob('soffice.exe')])
