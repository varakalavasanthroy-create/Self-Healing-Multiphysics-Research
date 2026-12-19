"""Launch the original MLX CLI with a narrow Windows descriptor-limit adapter."""
import ctypes
import json
import os
from pathlib import Path
import runpy
import sys
import types

ROOT=Path(__file__).resolve().parents[1]
REPO=ROOT/'tool_review/kevin0818-lxd'

if os.name=='nt':
    resource=types.ModuleType('resource')
    resource.RLIMIT_NOFILE=7

    def setrlimit(kind,limits):
        if kind!=resource.RLIMIT_NOFILE:
            raise ValueError('Only the MLX-LM descriptor-limit initialization is supported')
        count,_=limits
        set_max=ctypes.CDLL('ucrtbase')._setmaxstdio
        set_max.argtypes=[ctypes.c_int]
        set_max.restype=ctypes.c_int
        if set_max(count)<0:
            raise OSError('Could not set the Windows C runtime descriptor limit')

    resource.setrlimit=setrlimit
    sys.modules['resource']=resource

def run_one_candidate(input_file, output_file, model_path):
    """Use the repository's first exact adapter pass without waiting for all variants."""
    script = runpy.run_path(str(REPO/'scripts/interactive_rewrite.py'))
    sentence = Path(input_file).read_text(encoding='utf-8').strip()
    model, tokenizer = script['mlx_load'](model_path, adapter_path=str(REPO/'adapter'))
    message = script['SYS_SINGLE_PARAPHRASE'] + '\n\nSentence:\n' + sentence
    raw = script['_mlx_gen'](model, tokenizer, [{'role': 'user', 'content': message}],
                             max_tokens=24, temperature=.25, top_p=.9)
    candidate = script['_clean_candidate'](raw)
    assert candidate, 'The model returned no caption.'
    Path(output_file).write_text(json.dumps({'input': sentence, 'candidate': candidate,
                                             'native_adapter': True}, ensure_ascii=False, indent=2)+'\n',
                                 encoding='utf-8')
    print('Completed one native Gemma adapter candidate.')


if sys.argv[1:]==['--probe']:
    import mlx_lm
    from mlx import core as mx
    print('MLX-LM version:',mlx_lm.__version__)
    print('Device:',mx.default_device())
elif sys.argv[1:2]==['--single']:
    run_one_candidate(*sys.argv[2:])
else:
    runpy.run_path(str(REPO/'scripts/interactive_rewrite.py'),run_name='__main__')
