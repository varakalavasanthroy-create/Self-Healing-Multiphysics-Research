function out=healingEnergyClosure(alpha,p)
%HEALINGENERGYCLOSURE Explicit MEAN-FIELD hypothesis, not experimental recovery.
% p: alphaBond, exponent, bondedAreaFraction, mixingEfficiency, residualGc,
%    localFullyCuredGc, virginGc, healedEprime, virginEprime (SI).
% bondedAreaFraction must come from wetted/bonded AREA, not filled volume alone.
    fields={'alphaBond','exponent','bondedAreaFraction','mixingEfficiency', ...
        'residualGc','localFullyCuredGc','virginGc','healedEprime','virginEprime'};
    assert(all(isfield(p,fields)),'Enhancement:Inputs','Missing closure fields.');
    for j=1:numel(fields)
        v=p.(fields{j});
        assert(isnumeric(v)&&isreal(v)&&isscalar(v)&&isfinite(v)&&v>=0, ...
            'Enhancement:Inputs','Invalid closure field.');
    end
    assert(p.alphaBond<1&&p.exponent>0&&p.bondedAreaFraction<=1&& ...
        p.mixingEfficiency<=1&&p.virginGc>0&&p.healedEprime>0&&p.virginEprime>0, ...
        'Enhancement:Inputs','Invalid closure bounds.');
    assert(isnumeric(alpha)&&isreal(alpha)&&all(isfinite(alpha(:)))&& ...
        all(alpha(:)>=0)&all(alpha(:)<=1),'Enhancement:Inputs','Invalid conversion.');
    out.bondMaturity=(max(alpha-p.alphaBond,0)/(1-p.alphaBond)).^p.exponent;
    out.effectiveGc=p.residualGc+p.bondedAreaFraction*p.mixingEfficiency* ...
        p.localFullyCuredGc*out.bondMaturity;
    out.etaG=out.effectiveGc/p.virginGc;
    out.etaK=sqrt((p.healedEprime/p.virginEprime)*out.etaG);
    out.note='Mean-field area/energy closure requiring calibration; no stress redistribution, cohesive reopening or shrinkage solved. Ratios can exceed one and are not clipped.';
end
