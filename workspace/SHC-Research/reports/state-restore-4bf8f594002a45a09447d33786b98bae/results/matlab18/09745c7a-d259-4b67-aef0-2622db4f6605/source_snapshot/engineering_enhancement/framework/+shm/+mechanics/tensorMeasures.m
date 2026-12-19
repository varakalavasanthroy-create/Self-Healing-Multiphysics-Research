function result = tensorMeasures(stress, E, nu)
%TENSORMEASURES Ordered eigenvalues and objective measures of symmetric stress.
% stress: 3-by-3-by-N Pa. Optional E (Pa), nu supply isotropic 3-D strain.
% principal directions are columns, ordered descending; signs at repeated
% eigenvalues are arbitrary. Tensile maximum uses the positive part only.
    arguments
        stress (3,3,:) double {mustBeFinite,mustBeReal}
        E (1,1) double = NaN
        nu (1,1) double = NaN
    end
    n = size(stress,3);
    result.principals = zeros(3,n);
    result.principalDirections = zeros(3,3,n);
    result.vonMises = zeros(1,n);
    result.meanStress = zeros(1,n);
    if ~isnan(E)
        assert(isfinite(E) && E>0 && isfinite(nu) && nu > -1 && nu < .5, ...
            'shm:InvalidElasticity','Require E > 0 and -1 < nu < 0.5.');
        result.strain = zeros(3,3,n);
    end
    for k = 1:n
        s = stress(:,:,k);
        assert(norm(s-s.','fro') <= 1e-12*max(norm(s,'fro'),realmin), ...
            'shm:NonSymmetricStress','Stress must be symmetric: query %d, skew %.6g Pa, norm %.6g Pa.', ...
            k,norm(s-s.','fro'),norm(s,'fro'));
        [v,d] = eig((s+s.')/2,'vector');
        [d,order] = sort(d,'descend');
        result.principals(:,k) = d;
        result.principalDirections(:,:,k) = v(:,order);
        result.meanStress(k) = trace(s)/3;
        dev = s-result.meanStress(k)*eye(3);
        result.vonMises(k) = sqrt(1.5*sum(dev(:).^2));
        if ~isnan(E)
            result.strain(:,:,k) = ((1+nu)*s-nu*trace(s)*eye(3))/E;
        end
    end
    result.tensileMax = max(result.principals(1,:),0);
    result.maxPrincipal = result.principals(1,:);
    result.tauMax = (result.principals(1,:)-result.principals(3,:))/2;
end
