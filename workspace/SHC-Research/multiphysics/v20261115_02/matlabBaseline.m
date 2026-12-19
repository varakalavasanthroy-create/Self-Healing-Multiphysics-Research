function matlabBaseline(level,bulk)
% Independent linear tetra FE on the SAME corner mesh as quadratic MAPDL.
% SI. Three-region geometry is NOT replaced by an exact spherical crack law.
% Core uniform compressibility implemented via scalar pressure constraint.
if nargin<2,bulk=2e9;end
validateattributes(bulk,{'double'},{'scalar','finite','positive'});
label=sprintf('L%d',level);if bulk~=2e9,label=sprintf('L%d_K%.0f',level,bulk);end
here=fileparts(mfilename('fullpath'));out=fullfile(here,'matlab',label);assert(~isfolder(out));mkdir(out);
m=load(fullfile(here,'meshes',sprintf('L%d',level),'mesh.mat'));
t=double(m.tet(:,1:4));active=unique(t(:));n=numel(active);map=zeros(size(m.xyz,1),1);map(active)=1:n;t=map(t);X=m.xyz(active,:);ne=size(t,1);
I=zeros(ne*144,1);J=I;V=I;Em=[3.4e9,3.12e9];nu=[.35,.37];D=cell(2,1);
for k=1:2
 la=Em(k)*nu(k)/((1+nu(k))*(1-2*nu(k)));mu=Em(k)/(2*(1+nu(k)));
 D{k}=diag([repmat(2*mu,1,3),repmat(mu,1,3)]);D{k}(1:3,1:3)=D{k}(1:3,1:3)+la;
end
% Independent patch and rigid-motion checks on the actual mesh's first element.
for e=1:ne
 nodes=t(e,:);xe=X(nodes,:);A=[ones(4,1),xe];G=A\eye(4);grad=G(2:4,:);vol=abs(det(xe(2:4,:)-xe(1,:)))/6;
 B=zeros(6,12);
 for a=1:4
  g=grad(:,a);j=3*a-2:3*a;B(:,j)=[g(1),0,0;0,g(2),0;0,0,g(3);g(2),g(1),0;0,g(3),g(2);g(3),0,g(1)];
 end
 if e==1
  assert(norm(B*repmat([1;2;3],4,1))<1e-7);
  affine=xe*[.001,.002,0;0,.003,0;0,0,.004]';strain=B*reshape(affine',[],1);
  assert(norm(strain-[.001;.003;.004;.002;0;0])<1e-12);
 end
 ke=B'*D{m.material(e)}*B*vol;dof=reshape([3*nodes-2;3*nodes-1;3*nodes],[],1);[ii,jj]=ndgrid(dof,dof);r=(e-1)*144+(1:144);I(r)=ii(:);J(r)=jj(:);V(r)=ke(:);
end
K=sparse(I,J,V,3*n,3*n);clear I J V;
bc=zeros(n,3);coreV=0;
for f=double(m.cavity_faces(:,1:3))'
 ids=map(f);p=X(ids,:);av=cross(p(2,:)-p(1,:),p(3,:)-p(1,:))/2;av=av*sign(dot(av,mean(p)));
 bc(ids,:)=bc(ids,:)+repmat(av/3,3,1);coreV=coreV+dot(av,mean(p))/3;
end
b=sparse(reshape(bc',[],1));H=[K,-b;-b',-coreV/bulk];
upper=find(abs(X(:,2)-double(m.L_m)/2)<1e-12);lower=find(abs(X(:,2)+double(m.L_m)/2)<1e-12);
fixed=reshape([3*[lower;upper]-2,3*[lower;upper]-1,3*[lower;upper]]',[],1);free=setdiff((1:3*n+1)',fixed);
prescribed=zeros(numel(fixed),4);directions=[0,1,0;1,0,0;0,0,1;1,1,1]*1e-8;
for k=1:4
 uv=[repmat(-directions(k,:)/2,numel(lower),1);repmat(directions(k,:)/2,numel(upper),1)];prescribed(:,k)=reshape(uv',[],1);
end
U=zeros(3*n+1,4);U(fixed,:)=prescribed;U(free,:)=H(free,free)\(-H(free,fixed)*prescribed);
R=H*U;residual=max(vecnorm(R(free,:),Inf,1)./max(vecnorm(R(fixed,:),Inf,1),realmin));assert(residual<1e-7);
energy=zeros(1,4);work=energy;balance=zeros(3,4);
for k=1:4
 energy(k)=.5*U(1:3*n,k)'*K*U(1:3*n,k)+.5*coreV/bulk*U(end,k)^2;
 work(k)=.5*U(fixed,k)'*R(fixed,k);balance(:,k)=sum(reshape(R(1:3*n,k),3,n),2);
end
assert(max(abs(energy./work-1))<1e-8);
save(fullfile(out,'reference.mat'),'active','X','t','U','R','energy','work','balance','coreV','residual','-v7');
report=struct('version',version,'utc',char(datetime('now','TimeZone','UTC')),'level',level,'status','INDEPENDENT_LINEAR_TET_FE_EXECUTED','nodes',n,'elements',ne,'force_residual',residual,'energy_J',energy,'half_reaction_work_J',work,'fluid_pressure_Pa',U(end,:),'sif','NOT_CALCULATED_LINEAR_FE_HAS_NO_INDEPENDENT_SIF_EXTRACTOR','scope','Conditional fixed-crack linear elasticity, ideal bonded shell, uniform compressible sealed core; not rupture/experimental validation');
fid=fopen(fullfile(out,'execution.json'),'w');fwrite(fid,jsonencode(report,PrettyPrint=true));fclose(fid);
end
