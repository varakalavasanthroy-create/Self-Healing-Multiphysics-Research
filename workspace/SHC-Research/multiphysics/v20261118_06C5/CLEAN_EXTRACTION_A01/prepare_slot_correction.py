"""Correct the explicitly documented TNOP real-constant slot before remaining solves."""
from common import HERE, load, save, sha
from build_basic_benchmarks import write_case
from build_cracked_benchmark import build


def main():
    folder=HERE/'BENCHMARKS/CRACK_PRISM'
    stale=HERE/'PRELAUNCH_CORRECTIONS/CRACK_PRISM_SLOT23'
    if (folder/'START.json').exists():
        raise ValueError('Preserve any executed attempt in place')
    stale.parent.mkdir(parents=True,exist_ok=False)
    folder.rename(stale)
    build()
    prior=HERE/'BENCHMARKS/FLAT_CYCLE'
    m=load(prior/'INPUT.json')
    lines=(prior/'case.inp').read_text().splitlines()
    lines.insert(lines.index('R,1,,,1,-5e-10')+1,'RMODIF,1,24,-1e-6')
    lines.insert(lines.index('EQSLV,SPARSE')+1,'CNVTOL,F,1e-6,1e-5,2,1e-12')
    lines.insert(lines.index('/EXIT,NOSAVE'),'SAVE')
    hypothesis='Slot 23 is SLTO. Table 174.1 identifies TNOP as slot 24. Use absolute 1 Pa from the frozen criterion plus force convergence referenced to 1 N. Geometry, pressure and loading path unchanged.'
    write_case('FLAT_CYCLE_TNOP24',lines,{**m,'source_case':'FLAT_CYCLE','native_FE_hypothesis':hypothesis})
    save(HERE/'BENCHMARK_CORRECTIONS/TNOP_SLOT_DIAGNOSIS.json',{
        'initial_flat_attempt':'FLAT_CYCLE_TNOP used slot 23. Its log explicitly retains default TNOP. This consumed one native solve.',
        'native_table':'2026 R1 Tables 174.1 and 175.1, slot 23 SLTO, slot 24 TNOP',
        'unrun_crack_input_sha256':sha(stale/'case.inp'),'new_crack_input_sha256':sha(folder/'case.inp'),
        'hypothesis':hypothesis,'frozen_criteria_unchanged':True,
    })


if __name__=='__main__':
    main()
