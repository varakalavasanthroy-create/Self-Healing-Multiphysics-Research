function out=profileGeometry(x,gap,width,filledVolume)
%PROFILEGEOMETRY Exact integrals on a piecewise-linear, positive full-gap slit.
% x,gap,width in m; filledVolume m^3. ResistanceGeometry in m^-3.
% Inverts local volume using a stable quadratic root. Excludes lateral walls.
    x=x(:); gap=gap(:);
    assert(numel(x)>=2&&numel(gap)==numel(x)&&all(isfinite(x))&&all(diff(x)>0)&& ...
        all(isfinite(gap))&&all(gap>0),'shm:ProfileInput','Increasing x and positive gaps required.');
    validateattributes(width,{'double'},{'real','scalar','finite','positive'});
    validateattributes(filledVolume,{'double'},{'real','scalar','finite','nonnegative'});
    dx=diff(x); volume=[0;cumsum(width*dx.*(gap(1:end-1)+gap(2:end))/2)];
    resistance=[0;cumsum(6*dx.*(gap(1:end-1)+gap(2:end))./ ...
        (width*gap(1:end-1).^2.*gap(2:end).^2))];
    V=min(filledVolume,volume(end));
    j=find(volume<=V,1,'last'); j=min(j,numel(x)-1);
    v=(V-volume(j))/width; slope=(gap(j+1)-gap(j))/dx(j);
    distance=2*v/(gap(j)+sqrt(max(gap(j)^2+2*slope*v,0)));
    distance=min(max(distance,0),dx(j)); w=gap(j)+slope*distance;
    out.front=x(j)+distance; out.gap=w;
    out.resistanceGeometry=resistance(j)+6*distance*(gap(j)+w)/(width*gap(j)^2*w^2);
    out.domainVolume=volume(end); out.volumeNodes=volume;
    out.resistanceNodes=resistance;
end
