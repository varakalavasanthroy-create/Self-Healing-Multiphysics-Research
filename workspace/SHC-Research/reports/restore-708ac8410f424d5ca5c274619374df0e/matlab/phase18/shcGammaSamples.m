function samples=shcGammaSamples(generator,shape,scale,N)
%SHCGAMMASAMPLES Declared gamma sampler for the distribution-shape study.
% Marsaglia-Tsang rejection method; independent stream, no Statistics Toolbox.
    validateattributes(shape,{'double'},{'scalar','finite','positive'});
    validateattributes(scale,{'double'},{'scalar','finite','positive'});
    validateattributes(N,{'double'},{'scalar','integer','positive'});
    if shape<1
        samples=shcGammaSamples(generator,shape+1,scale,N).*rand(generator,N,1).^(1/shape);
        return
    end
    d=shape-1/3; c=1/sqrt(9*d); samples=zeros(N,1); count=0;
    while count<N
        batch=max(32,ceil(1.1*(N-count)));
        x=randn(generator,batch,1); v=(1+c*x).^3; u=rand(generator,batch,1);
        positive=v>0;
        keep=false(batch,1);
        keep(positive)=log(u(positive))<.5*x(positive).^2+d*(1-v(positive)+log(v(positive)));
        accepted=d*v(keep)*scale; take=min(numel(accepted),N-count);
        samples(count+(1:take))=accepted(1:take); count=count+take;
    end
end
