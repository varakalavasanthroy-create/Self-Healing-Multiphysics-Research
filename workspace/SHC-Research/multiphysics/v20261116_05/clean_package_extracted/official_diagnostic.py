"""Release-matched official VM256 2D subset; independently generated geometry.

Not a3D postprocessor test. Tests CINT output visibility in a documented problem.
The full official deck contains SHPP,OFF in later3D branches; those are NOT run.
"""
import urllib.request,re,html,json
from common import HERE,save,sha,utc
from native_energy import solve
def main():
    folder=HERE/'official_VM256_2D';folder.mkdir(exist_ok=False)
    url='https://ansyshelp.ansys.com/public/Views/Secured/corp/v261/en/ans_vm/Hlp_V_VM256TXT.html'
    response=urllib.request.urlopen(url,timeout=30);raw=response.read();(folder/'official_source.html').write_bytes(raw)
    text=raw.decode('utf-8',errors='replace')
    blocks=re.findall(r'<pre[^>]*>(.*?)</pre>',text,re.S|re.I)
    if not blocks:raise ValueError('No official input pre block; do not invent deck')
    source=html.unescape(re.sub('<[^>]+>','',blocks[0]));(folder/'official_full_listing.txt').write_text(source)
    first=source.split('/CLEAR, NOSTART')[0]
    first=re.sub(r'_GEOMGEN\s*=\s*0','_GEOMGEN = 1',first,count=1)
    if 'SHPP,OFF' in first.replace(' ','').upper():raise ValueError('Unexpected disabled shape checking')
    before='/GOPR\n/OUTPUT,domains_before,txt\nCINT,LIST,1,ELEM\nCINT,LIST,2,ELEM\n/OUTPUT\n'
    after='/GOPR\n/OUTPUT,domains_after,txt\nCINT,LIST,1,ELEM\nCINT,LIST,2,ELEM\n/OUTPUT\n'
    first=re.sub(r'(?m)^(\s*)SOLVE\s*$',lambda m:before+'SOLVE\n'+after,first,count=1)
    first+='\n/OUTPUT,official_values,txt\n*STATUS,K\n*STATUS,J\n*STATUS,MF\n*STATUS,TS\n/OUTPUT\n/EXIT,NOSAVE\n'
    (folder/'crack.inp').write_text(first,encoding='ascii',errors='strict')
    save(folder/'source_manifest.json',dict(utc=utc(),url=url,raw_sha256=sha(folder/'official_source.html'),deck_sha256=sha(folder/'crack.inp'),changes=['Only2D PLANE183 branch','Documented _GEOMGEN=1 regeneration','Instrument CINT LIST before/after native solve','Preserve official values in file'],units='Official psi/inch reference, explicitly separate from SI campaign',not_claimed='Not the full official3D benchmark and not independent experimental evidence'))
    print(solve(folder))
if __name__=='__main__':main()
