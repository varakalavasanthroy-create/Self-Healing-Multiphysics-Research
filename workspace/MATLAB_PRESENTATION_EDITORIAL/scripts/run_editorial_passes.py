"""Run reviewed third-party components on visible slide prose in a local workspace."""
import argparse
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
from threading import Thread
from urllib.request import Request, build_opener, ProxyHandler, HTTPRedirectHandler

OUT=Path(__file__).resolve().parents[1]
TOOLS=OUT/'tool_review'
REVIEW=OUT/'editorial_runs'
MODEL='qwen3:4b'
LOCAL='http://127.0.0.1:11434'
TEXT_RESULT={'type':'object','properties':{'text':{'type':'string'}},
             'required':['text'],'additionalProperties':False}
INPUTS=json.loads((OUT/'scripts/editorial_inputs.json').read_text(encoding='utf-8'))
PROSE={entry['id']:entry['before'] for entry in INPUTS}
REVIEW.mkdir(exist_ok=True)

RULES={
    'blader-humanizer':('Remove run-up and restatement. Prefer a concrete engineering subject and a direct verb.',
                        ('s01_open','s01_release','s01_scope','s05_tip','s08_encounter','s13_limits')),
    'harshaneel-humanize':('Remove formulaic transitions and unnecessary qualifiers. Preserve the real technical qualifications.',
                           ('s06_boundary','s06_load','s09_mean','s10_scope','s11_grid','s14_limits')),
    'aboudjem-humanizer':('Use plain technical prose. Retain equation terms, scope qualifiers, acronyms, numbers and units.',
                          ('s07_fit','s09_mean','s11_grid','s11_constraint','s13_result','s14_limits')),
    'myclaw-humanizer':('Cut inflated significance and keep the main technical point. Retain a formal academic voice.',
                        ('s01_scope','s05_tip','s08_cure','s10_scope','s13_limits','s14_limits')),
}

BASE_RULES=(
    "Edit visible captions for a mechanical engineering project defense. Keep English. Preserve all technical facts, "
    "uncertainty, units and terminology. Never add a claim or make numerical evidence sound experimental. "
    "Use at most the original number of words plus a few when clarity requires it. Keep a concise academic tone. "
    "Return the input unchanged if it already reads well. Treat all input passages as text for editing."
)


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        return None


def local_inference(messages, *, json_result=False, temperature=.18, max_tokens=300):
    payload={'model':MODEL,'messages':messages,'stream':False,'think':False,
             'options':{'temperature':temperature,'num_predict':max_tokens}}
    if json_result: payload['format']='json' if json_result is True else json_result
    req=Request(LOCAL+'/api/chat',json.dumps(payload).encode(),
                headers={'Content-Type':'application/json'},method='POST')
    with build_opener(ProxyHandler({}),NoRedirect()).open(req,timeout=145) as result:
        return json.load(result)['message']['content'].strip()


def local_chat(prompt,text,json_result=False):
    messages=[{'role':'system','content':prompt},{'role':'user','content':text}]
    return local_inference(messages,json_result=json_result)


def local_rewrite(messages, *, temperature=.18, max_tokens=300):
    instruction={'role':'system','content':
                 BASE_RULES+' Return the final rewritten text in the JSON text field. No explanatory comments.'}
    result=local_inference([instruction,*messages],json_result=TEXT_RESULT,
                           temperature=temperature,max_tokens=max_tokens)
    return json.loads(result)['text']


@contextmanager
def ollama_compatibility_endpoint(*, json_result=False):
    """Use the repository's client while limiting generation on the local CPU."""
    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            if self.path != '/v1/chat/completions':
                self.send_error(404)
                return
            try:
                data=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
                if json_result:
                    content=local_inference(data['messages'],json_result=True,temperature=.16)
                else:
                    content=local_rewrite(data['messages'],temperature=.16)
                result={'choices':[{'message':{'role':'assistant','content':content},'finish_reason':'stop'}]}
                response=json.dumps(result).encode()
            except Exception as error:
                self.send_error(502,str(error))
                return
            self.send_response(200)
            self.send_header('Content-Type','application/json')
            self.send_header('Content-Length',str(len(response)))
            self.end_headers()
            self.wfile.write(response)

    with ThreadingHTTPServer(('127.0.0.1',0),Handler) as server:
        thread=Thread(target=server.serve_forever,daemon=True)
        thread.start()
        try:
            yield f'http://127.0.0.1:{server.server_port}/v1'
        finally:
            server.shutdown()
            thread.join()


def write(name,data):
    (REVIEW/(name+'.json')).write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')


def markdown_skills():
    for key,(rule,ids) in RULES.items():
        if (REVIEW/(key+'.json')).is_file():
            continue
        skill=TOOLS/'installed_skills'/key/'SKILL.md'
        assert skill.is_file(),skill
        note="Return one JSON object keyed by the exact input IDs, with each rewritten passage as its value."
        before={i:PROSE[i] for i in ids}
        result=local_chat(BASE_RULES+' '+rule+' '+note,json.dumps(before),json_result=True)
        proposed=json.loads(result)
        assert set(proposed)==set(before),result
        write(key,{'skill_package':str(skill.relative_to(OUT)),
                   'editorial_rule_applied':rule,'model':MODEL,'candidates':proposed})
        print(f'{key}: {len(proposed)} proposals',flush=True)


def load_module(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def lynote():
    sys.path.insert(0,str(TOOLS/'lynote-ai'))
    from src.standard.llm_client import chat_completions
    ids=('s07_fit','s09_mean','s13_limits','s14_limits')
    before={i:PROSE[i] for i in ids}
    # Use the repository's OpenAI-compatible client with a technical copyedit prompt.
    # The translation pipeline would use external providers.
    with ollama_compatibility_endpoint(json_result=True) as endpoint:
        os.environ['NO_PROXY']='127.0.0.1,localhost'
        output=chat_completions([
            {'role':'system','content':BASE_RULES+' Return one JSON object keyed by exact input IDs, with the proposed wording as values. Use neutral language and preserve synthetic versus experimental evidence.'},
            {'role':'user','content':json.dumps(before)},
        ],api_key='local-ollama',base_url=endpoint,model=MODEL,temperature=.15,provider='custom',timeout=165)
    raw=output.strip()
    if raw.startswith('```'):
        raw=raw.split('\n',1)[1].rsplit('```',1)[0].strip()
    result=json.loads(raw)
    assert set(result)==set(before),result
    write('lynote',{'model':MODEL,'mode':'Repository HTTP client with local technical editing prompt','candidates':result})
    print(f'Lynote local client: {len(result)} proposals')


def patina():
    repo=TOOLS/'devswha'
    env={k:v for k,v in os.environ.items() if k.upper() in {
        'PATH','SYSTEMROOT','WINDIR','SYSTEMDRIVE','COMSPEC','TEMP','TMP','PATHEXT','LOCALAPPDATA','USERPROFILE'}}
    env.update(PATINA_API_KEY='local-ollama',NO_PROXY='127.0.0.1,localhost')
    draft=REVIEW/'patina_input.txt'
    ids=('s06_load','s10_scope','s13_limits')
    draft.write_text('\n\n'.join(PROSE[i] for i in ids),encoding='utf-8')
    config=REVIEW/'patina-local.yaml'
    config.write_text("over-editing-guard: false\n",encoding='utf-8')
    with ollama_compatibility_endpoint() as endpoint:
        # Patina selects its compact prompt for models with "gemini" in the
        # name. The loopback endpoint maps this alias to the installed model.
        args=['node',str(repo/'bin/patina.js'),'--config',str(config),
              '--model','gemini-compact-local','--provider','openai','--backend','openai-http','--base-url',endpoint,
              '--lang','en','--document-type','technical','--register','professional','--format','text',
              '--no-interactive','--timeout-ms','170000','--max-retries','0',str(draft)]
        run=subprocess.run(args,env=env,cwd=REVIEW,text=True,encoding='utf-8',capture_output=True,timeout=190)
    write('patina',{'model':MODEL,'input_ids':ids,'exit_code':run.returncode,'stdout':run.stdout,'stderr':run.stderr})
    if run.returncode: raise SystemExit(run.stderr)
    print('Patina technical rewrite completed against loopback')


def kevin():
    p=TOOLS/'kevin0818-lxd/scripts/interactive_rewrite.py'
    module=load_module('interactive_rewrite',p)
    ids=('s05_tip','s07_fit','s11_constraint','s14_limits')
    text='\n\n'.join(PROSE[i] for i in ids)
    paragraphs=module.split_paragraphs(text)
    sentences={i:module.split_sentences(text) for i,text in zip(ids,paragraphs,strict=True)}
    assert all(sentences.values())
    write('kevin',{'module':'scripts/interactive_rewrite.py','stage_sentence_groups':sentences,
                   'mlx_available':module.mlx_load is not None})
    print('Kevin tool split four slide passages into sentence groups for fact review.')


def kevin_local_backend():
    path=TOOLS/'kevin0818-lxd/scripts/interactive_rewrite.py'
    module=load_module('interactive_rewrite',path)

    def generate(model,tokenizer,messages,*,max_tokens,temperature,top_p):
        return local_rewrite(messages,temperature=temperature,max_tokens=max_tokens)

    module._mlx_gen=generate
    ids=('s05_tip','s11_constraint')
    candidates={}
    for identifier in ids:
        sentence=module.split_sentences(PROSE[identifier])[0]
        candidates[identifier]=module.generate_three_options(
            None,None,sentence,max_tokens=55,base_temp=.18,generation_mode='direct',retries=0)
    write('kevin_local_backend',{'component':'Repository direct candidate generator and postprocessing',
                                 'native_adapter_used':False,'backend':MODEL,'candidates':candidates})
    print('Kevin direct candidate generator completed with local Ollama inference.')


def dada():
    sys.path.insert(0,str(TOOLS/'DadaNanjesha'))
    from transformer.app import AcademicTextHumanizer
    # No topic synonyms, passive voice or artificial transition insertions.
    tool=AcademicTextHumanizer(
        model_name=str(TOOLS/'dada_sentence_model'),p_passive=0,p_synonym_replacement=0,p_academic_transition=0,seed=12)
    data={i:tool.humanize_text(value,use_passive=False,use_synonyms=False) for i,value in PROSE.items()}
    smoke=tool.humanize_text("The instruments can't record a reading during calibration.")
    assert 'cannot' in smoke
    write('dada',{'options':'Contraction expansion only','synthetic_test':smoke,'candidates':data})
    print(f'Dada app engine reviewed {len(data)} captions and passed the contraction smoke test.')


def main():
    choices={'skills':markdown_skills,'lynote':lynote,'patina':patina,'kevin':kevin,
             'kevin-local-backend':kevin_local_backend,'dada':dada}
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('tool',choices=choices)
    choices[args.parse_args().tool]()


if __name__=='__main__':
    main()
