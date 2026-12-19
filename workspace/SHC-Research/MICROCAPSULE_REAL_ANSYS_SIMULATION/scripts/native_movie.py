"""Actual native Fluent PNG sequence; only factual text annotations added."""
import json,os,sys,hashlib
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
BASE=Path(__file__).resolve().parents[1];ROOT=BASE.parent;sys.path.insert(0,str(ROOT))
os.environ.setdefault('PREFECT_API_URL','http://127.0.0.1:4200/api');os.environ.setdefault('PREFECT_HOME',str(ROOT/'.prefect'))
if os.environ['PREFECT_API_URL']!='http://127.0.0.1:4200/api':raise RuntimeError('Loopback only')
from prefect import flow
from workflows.evidence_research import fixed_resource_slot,matlab_batch,q
from shc.core import resources
@flow(name='shc-native-fluent-png-evidence-movie',retries=0)
def run(name):
    evidence=json.loads((BASE/'14_numerical_verification'/f'{name}_evidence_animation.json').read_text());assert evidence['status']=='TRACEABILITY_PASSED'
    h=json.loads((BASE/'08_fluent_cases'/name/'history.json').read_text());folder=BASE/'11_animation_frames'/name/'native_labelled';folder.mkdir(exist_ok=False);manifest=[]
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',30);small=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',24)
    for i,row in enumerate(h):
        src=BASE/row['native_png'];im=Image.open(src).convert('RGB');assert im.size==(1920,1080);draw=ImageDraw.Draw(im)
        draw.text((35,25),f"CFD01 · actual native Fluent VOF · physical time {row['physical_time_s']*1e6:.3f} µs · step {row['step']}",font=font,fill='#182c44')
        draw.text((35,75),'DIAGNOSTIC RESULT · prescribed openings · limited release · numerical refinement remains OPEN',font=small,fill='#a14813')
        draw.text((35,995),f"Core {row['capsule_liquid_m3']*1e12:.6f} nL | Crack filled {row['crack_filling_fraction']*100:.4f}% | No computed mechanical rupture/cure/recovery",font=small,fill='#182c44')
        target=folder/f'frame_{i:04d}.png';im.save(target);manifest.append({'frame':target.relative_to(BASE).as_posix(),'native_png':row['native_png'],'native_png_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'source_data':row['data_file'],'source_data_sha256':row['data_sha256'],'physical_time_s':row['physical_time_s'],'step':row['step']})
    video=BASE/'12_animation_videos'/name;(video/'native_frame_to_time.json').write_text(json.dumps(manifest,indent=2))
    images=[Image.open(BASE/r['frame']).convert('RGB').resize((960,540)) for r in manifest];images[0].save(video/'native_preview.gif',save_all=True,append_images=images[1:],duration=250,loop=0)
    for im in images:im.close()
    log=BASE/'17_execution_logs'/f'{name}_native_video_matlab';log.mkdir(exist_ok=False)
    with fixed_resource_slot('heavy-solver.lock'):
        resources(ROOT);matlab_batch(f"addpath('{q(BASE/'13_matlab_validation')}');encodeNativeEvidence('{q(BASE)}','{name}');",log)
    return json.loads((video/'NATIVE_VIDEO_VERIFICATION.json').read_text())
if __name__=='__main__':run(sys.argv[1])
