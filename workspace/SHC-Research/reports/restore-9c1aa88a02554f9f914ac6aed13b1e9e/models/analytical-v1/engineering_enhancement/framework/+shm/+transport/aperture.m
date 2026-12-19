function out=aperture(normalJump,residualGap,dilationGap,connected)
%APERTURE Kinematic full-gap contract for mechanically supported flow access.
% Lengths in m. residualGap must be measured, dilationGap solved/measured.
% Pure shear tangential jumps are NOT accepted as normal gap. Clipping enforces
% nonpenetration kinematically; this does not solve contact pressure/friction.
    assert(isnumeric(normalJump)&&isreal(normalJump)&&all(isfinite(normalJump(:))), ...
        'shm:ApertureInput','Normal displacement jump must be finite real.');
    assert(isnumeric(residualGap)&&isreal(residualGap)&&all(isfinite(residualGap(:)))&&all(residualGap(:)>=0), ...
        'shm:ApertureInput','Measured residual gap must be nonnegative.');
    assert(isnumeric(dilationGap)&&isreal(dilationGap)&&all(isfinite(dilationGap(:)))&&all(dilationGap(:)>=0), ...
        'shm:ApertureInput','Solved dilation must be nonnegative.');
    assert(islogical(connected),'shm:ApertureInput','Connectivity must be logical.');
    inputs={normalJump,residualGap,dilationGap,connected}; reference=[];
    for j=1:numel(inputs)
        if ~isscalar(inputs{j})
            if isempty(reference), reference=size(inputs{j});
            else
                assert(isequal(reference,size(inputs{j})),'shm:ApertureInput', ...
                    'Nonscalar inputs must have matching shapes; implicit matrix expansion is not aperture data.');
            end
        end
    end
    out.gap=max(normalJump+residualGap+dilationGap,0).*connected;
    out.open=out.gap>0;
    out.scope='Kinematic gap from explicit inputs; no contact/friction/roughness equilibrium solved';
end
