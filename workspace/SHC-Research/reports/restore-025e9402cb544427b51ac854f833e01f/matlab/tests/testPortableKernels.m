function tests=testPortableKernels
    tests=functiontests(localfunctions);
end
function setupOnce(t)
    root=fileparts(fileparts(fileparts(mfilename('fullpath'))));
    original=path; t.addTeardown(@path,original);
    addpath(fullfile(root,'models','analytical-v1','engineering_enhancement','framework'));
    setupFramework();
end
function testNumericalEquilibriumOfEveryMode(t)
    kernels=threeRegionModeKernels();
    for nu=[-.2,.21,.37]
        for r=[.5,.9,1.6]
            for theta=[.3,.9,2.5]
                for mode=1:4
                    h=1e-4; f=kernels.full{mode}; G=1.3;
                    s=values(f,r,theta,G,nu);
                    dr=(values(f,r-2*h,theta,G,nu)-8*values(f,r-h,theta,G,nu) ...
                        +8*values(f,r+h,theta,G,nu)-values(f,r+2*h,theta,G,nu))/(12*h);
                    dt=(values(f,r,theta-2*h,G,nu)-8*values(f,r,theta-h,G,nu) ...
                        +8*values(f,r,theta+h,G,nu)-values(f,r,theta+2*h,G,nu))/(12*h);
                    residual=[dr(1)+(dt(2)+2*s(1)-s(3)-s(4)+s(2)*cot(theta))/r; ...
                        dr(2)+(dt(3)+3*s(2)+(s(3)-s(4))*cot(theta))/r];
                    t.verifyLessThan(norm(residual)/(max(norm(s),1)/r),1e-8);
                end
            end
        end
    end
end
function testPolesRemainFinite(t)
    k=threeRegionModeKernels();
    for i=1:4
        t.verifyTrue(all(isfinite(values(k.full{i},1,0,1,.37))));
        t.verifyTrue(all(isfinite(values(k.full{i},1,pi,1,.37))));
    end
end
function s=values(f,r,theta,G,nu)
    s=cellfun(@(g)g(r,theta,G,nu),f);
end
