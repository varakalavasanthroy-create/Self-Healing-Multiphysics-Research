function out=proportionalCohesive(magnitude,direction,p,previousMaximum)
%PROPORTIONALCOHESIVE Three-direction bilinear CZM for a FIXED loading direction.
% Magnitude and previousMaximum m; unit direction [normal,shear1,shear2].
% p.stiffness Pa/m, strength Pa, Gc J/m^2: explicit 1x3 arrays.
% p.interactionExponent>0 defines a calibrated power energy surface hypothesis.
% Normal direction>=0; compression/friction and changing-direction histories
% require a separate contact/nonproportional model. Bond formation reference
% separation must be subtracted by caller before applying this law.
    assert(isstruct(p)&&all(isfield(p,{'stiffness','strength','Gc','interactionExponent'})), ...
        'shm:CohesiveInput','Missing cohesive parameters.');
    for name={'stiffness','strength','Gc'}
        v=p.(name{1});
        assert(isequal(size(v),[1,3])&&isreal(v)&&all(isfinite(v))&&all(v>0), ...
            'shm:CohesiveInput','Positive 1x3 mode properties required.');
    end
    validateattributes(p.interactionExponent,{'double'},{'real','scalar','finite','positive'});
    assert(isequal(size(direction),[1,3])&&isreal(direction)&&all(isfinite(direction))&& ...
        abs(norm(direction)-1)<1e-10&&direction(1)>=0, ...
        'shm:CohesiveInput','Fixed unit direction with nonnegative normal component required.');
    assert(isreal(magnitude)&&all(isfinite(magnitude(:)))&&all(magnitude(:)>=0)&& ...
        isscalar(previousMaximum)&&isfinite(previousMaximum)&&previousMaximum>=0, ...
        'shm:CohesiveInput','Nonnegative separations required.');
    Keff=sum(p.stiffness.*direction.^2);
    initial=1/sqrt(sum((p.stiffness.*direction./p.strength).^2));
    fractions=p.stiffness.*direction.^2/Keff;
    criticalEnergy=sum((fractions./p.Gc).^p.interactionExponent)^(-1/p.interactionExponent);
    final=2*criticalEnergy/(Keff*initial);
    assert(final>initial,'shm:CohesiveInput','Gc too small for chosen stiffness/strength.');
    history=cummax([previousMaximum;magnitude(:)]); history=history(2:end);
    damage=zeros(size(history)); k=history>initial;
    damage(k)=min(1,final*(history(k)-initial)./(history(k)*(final-initial)));
    out.traction=(1-damage).*magnitude(:).*(p.stiffness.*direction);
    out.damage=damage; out.maximumSeparation=history;
    out.initialSeparation=initial; out.finalSeparation=final;
    out.criticalEnergy=criticalEnergy; out.energyFractions=fractions;
    out.elasticEnergy=.5*(1-damage).*Keff.*magnitude(:).^2;
    out.scope='Fixed proportional direction; local cohesive hypothesis, not a crack propagation solver';
end
