"""Reproducible pixel-only native Fluent overview/opening diagnostic preview.
No Matplotlib, PyVista, invented contours, solver execution or time interpolation.
"""
import argparse,hashlib,json,re
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
BASE=Path(__file__).resolve().parents[1]
def run(version):
    if not re.fullmatch(r'native_pixel_diagnostic_v\d+',version):raise ValueError('Versioned output name required')
    folder=BASE/'12_animation_videos'/version;folder.mkdir(exist_ok=False);frames=folder/'frames';frames.mkdir()
    h=json.loads((BASE/'08_fluent_cases/CFD01_L0_A07/history.json').read_text())
    proof=json.loads((BASE/'14_numerical_verification/CFD01_L0_A07_acceptance.json').read_text())
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',30);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',24)
    mapping=[];previews=[];unique=set()
    for i,r in enumerate(h):
        src=BASE/r['native_png'];dat=BASE/r['data_file'];assert hashlib.sha256(dat.read_bytes()).hexdigest()==r['data_sha256']
        with np.load(BASE/r['npz']) as a:unique.add(hashlib.sha256(a['alpha'].tobytes()).hexdigest())
        im=Image.open(src).convert('RGB');assert im.size==(1920,1080)
        canvas=Image.new('RGB',(1920,1080),'white');d=ImageDraw.Draw(canvas)
        d.text((30,20),'Actual native Fluent VOF | finite capsule and connected crack | CFD01_L0_A07',font=font,fill='#162b3d')
        d.text((30,65),f"Physical time {r['physical_time_s']*1e6:.3f} microseconds | native step {r['step']} | prescribed openings",font=small,fill='#162b3d')
        canvas.paste(im.resize((1152,648),Image.Resampling.NEAREST),(0,120))
        canvas.paste(im.crop((970,505,1050,577)).resize((640,576),Image.Resampling.NEAREST),(1210,160))
        d.text((1210,125),'Opening detail: 8x native pixels',font=small,fill='#162b3d')
        d.text((30,790),'Native Fluent pixels only. No new contours or intermediate solution states.',font=small,fill='#162b3d')
        d.text((30,840),f"Core liquid {r['capsule_liquid_m3']*1e12:.9f} nL | crack liquid {r['crack_liquid_m3']*1e12:.9f} nL | crack filled {r['crack_filling_fraction']*100:.5f}%",font=small,fill='#162b3d')
        d.text((30,890),f"Relative mass residual {proof['frame_to_time'][i]['mass_balance_relative']:.3g} | VOF color range 0 to 1 | actual 2D calculation",font=small,fill='#162b3d')
        d.text((30,950),'DIAGNOSTIC ONLY: resolution gate FAILED; mesh/time accuracy NOT ESTABLISHED.',font=small,fill='#a14313')
        d.text((30,995),'No computed Mechanical rupture, crack growth, curing, mechanical recovery or experimental validation.',font=small,fill='#a14313')
        path=frames/f'frame_{i:04d}.png';canvas.save(path);previews.append(canvas.resize((960,540),Image.Resampling.NEAREST))
        mapping.append({'frame':path.relative_to(BASE).as_posix(),'step':r['step'],'physical_time_s':r['physical_time_s'],
          'native_png':r['native_png'],'native_png_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),
          'dat':r['data_file'],'dat_sha256':r['data_sha256'],'vof_sha256':hashlib.sha256(np.load(BASE/r['npz'])['alpha'].tobytes()).hexdigest(),
          'crop_source_pixels':[970,505,1050,577],'zoom':'8x nearest-neighbor native pixels; no field or temporal interpolation'})
    assert len(unique)==31
    previews[0].save(folder/'native_capsule_opening_preview.gif',save_all=True,append_images=previews[1:],duration=250,loop=0)
    (folder/'FRAME_TO_DAT.json').write_text(json.dumps(mapping,indent=2))
    return folder
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',required=True);a=p.parse_args();print(run(a.output))
