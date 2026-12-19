function out=slitNetwork(edges,length_m,width_m,gap_m,mu,boundaryNodes,boundaryPa)
% Saturated rigid slit graph. Junction continuity; no advancing two-phase
% front or curing. edges[E,2] node IDs, all SI; positive broad slit apertures.
validateattributes(edges,{'double'},{'real','finite','integer','positive','2d','ncols',2});
n=max(edges(:));ne=size(edges,1);
for v={length_m,width_m,gap_m}
 validateattributes(v{1},{'double'},{'real','finite','positive','vector','numel',ne});
end
validateattributes(mu,{'double'},{'real','scalar','finite','positive'});
validateattributes(boundaryNodes,{'double'},{'real','finite','integer','positive','vector','<=',n});
validateattributes(boundaryPa,{'double'},{'real','finite','vector','numel',numel(boundaryNodes)});
assert(numel(unique(boundaryNodes))==numel(boundaryNodes)&&all(edges(:,1)~=edges(:,2)), 'SHC:Network','Duplicate boundaries or self-loop');
G=width_m(:).*gap_m(:).^3./(12*mu*length_m(:));
B=sparse([(1:ne)';(1:ne)'],[edges(:,1);edges(:,2)],[ones(ne,1);-ones(ne,1)],ne,n);
K=B'*spdiags(G,0,ne,ne)*B;fixed=boundaryNodes(:);free=setdiff((1:n)',fixed);p=zeros(n,1);p(fixed)=boundaryPa;
if ~isempty(free)
 assert(rcond(full(K(free,free)))>1e-13,'SHC:Network','Unanchored/disconnected or ill-conditioned graph');
 p(free)=K(free,free)\(-K(free,fixed)*p(fixed));
end
q=G.*(B*p);balance=B'*q;
out.pressure_Pa=p;out.flow_m3_s=q;out.node_outflow_m3_s=balance;
out.internal_residual_m3_s=balance(free);
out.dissipation_W=sum(q.^2./G);out.boundary_power_W=p(fixed)'*balance(fixed);
end
