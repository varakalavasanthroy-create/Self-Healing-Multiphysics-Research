function out = architectureFGeometry(diameter_m, thickness_m, volume_fraction)
% SI spherical geometry in a single cubic verification cell. No material law.
arguments
    diameter_m (1,1) double {mustBeFinite,mustBePositive}
    thickness_m (1,1) double {mustBeFinite,mustBePositive}
    volume_fraction (1,1) double {mustBeFinite,mustBePositive}
end
assert(2*thickness_m < diameter_m,'SHC:Core','Nonzero core required');
assert(volume_fraction < pi/6,'SHC:Containment','Strict cube containment required');
r = diameter_m/2;
ri = r-thickness_m;
% This implementation forms the volume first, independently of Python's D*cbrt.
outer = pi*diameter_m^3/6;
side = (outer/volume_fraction)^(1/3);
out = struct('cell_side_m',side,'outer_radius_m',r,'inner_radius_m',ri,...
    'capsule_volume_m3',outer,'core_volume_m3',4*pi*ri^3/3,...
    'shell_volume_m3',4*pi*thickness_m*(3*r*r-3*r*thickness_m+thickness_m^2)/3,...
    'cell_volume_m3',side^3,'recovered_capsule_volume_fraction',outer/side^3);
values=cell2mat(struct2cell(out));
assert(all(isfinite(values)) && all(values>0),'SHC:Finite','Invalid scale');
assert(abs((out.core_volume_m3+out.shell_volume_m3)/outer-1)<1e-12,'SHC:Volume','Partition failed');
end
