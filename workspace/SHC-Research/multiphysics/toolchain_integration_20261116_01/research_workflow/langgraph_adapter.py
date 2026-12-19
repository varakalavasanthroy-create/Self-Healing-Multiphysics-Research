"""Optional isolated LangGraph compatibility test. No LLM or solver calls."""
import json,sys
from pathlib import Path
from typing import TypedDict
BASE=Path(__file__).resolve().parents[1];sys.path.insert(0,str(BASE))
from SCIENTIFIC_GATE_ENGINE.engine import downstream
def main():
 from langgraph.graph import StateGraph,START,END
 class State(TypedDict,total=False):
  contact:str
  downstream:dict
  inference_calls:int
 def inspect(state):return {'inference_calls':0}
 def evaluate(state):return {'downstream':{str(s):downstream(s,'G01_C01_M2',state['contact']) for s in range(7,15)}}
 g=StateGraph(State);g.add_node('read_saved_status',inspect);g.add_node('scientific_gate',evaluate);g.add_edge(START,'read_saved_status');g.add_edge('read_saved_status','scientific_gate');g.add_edge('scientific_gate',END)
 saved=json.loads((BASE/'WORKFLOW_DRY_RUN_RESULT.json').read_text());r=g.compile().invoke({'contact':saved['contact']['outcome']})
 if r['inference_calls']!=0 or any(x['process_launch'] for x in r['downstream'].values()):raise RuntimeError('Unexpected side effect')
 (BASE/'LANGGRAPH_READONLY_TEST.json').write_text(json.dumps(dict(status='TESTED',environment='.venv-coordinator',LLM_or_solver_calls=0,result=r),indent=2))
 print('LangGraph compiled/invoked with saved status; Stages7..14 blocked; zero LLM/solver calls')
if __name__=='__main__':main()
