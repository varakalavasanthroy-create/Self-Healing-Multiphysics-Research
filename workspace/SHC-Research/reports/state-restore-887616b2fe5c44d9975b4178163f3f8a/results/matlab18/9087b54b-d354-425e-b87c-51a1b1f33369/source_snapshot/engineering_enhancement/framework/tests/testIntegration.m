function tests=testIntegration
    tests=functiontests(localfunctions);
end
function testPureModesDoNotInventAccess(t)
    c=ProjectConfig(); [p,k]=syntheticInputs();
    q=shm.mechanics.shellQuadrature(c.capsuleInnerRadius,c.capsuleOuterRadius,2,4,8);
    for K=[.4e6,0,0;0,.4e6,0;0,0,.4e6].'
        f=shm.mechanics.mixedModeField(K',c.crackTipDistance,0,c.matrixE,c.matrixNu);
        shell=shm.mechanics.threeRegionCapsule(f.stress(:,:,1),q.points,c,Interfaces=false);
        hazard=shm.damage.volumetricWeibull(shell.stress,q.weights,120e6,4,c.shellVolume);
        t.verifyGreaterThanOrEqual(hazard.probability,0); t.verifyLessThanOrEqual(hazard.probability,1);
        d=shm.mechanics.faceJumps(K',p.x,c.matrixE,c.matrixNu);
        a=shm.transport.aperture(d.opening(:),0,0,true); p.gap=a.gap;
        result=shm.transport.finiteReservoir(p,k);
        if K(1)>0
            t.verifyGreaterThan(result.filledVolume(end),0);
        else
            t.verifyEqual(result.filledVolume(end),0);
            t.verifyEqual(result.stopReason,'NO_CONNECTED_OPEN_PATH');
        end
    end
end
function testLocalSensitivityAndConvergence(t)
    p=struct('a',2,'b',3);
    s=shm.validation.localSensitivity(@(x)[x.a^2*x.b,0],p,["a","b"],["product","zero"],.01);
    t.verifyEqual(s.elasticity(:,1),[2;1],'AbsTol',1e-12);
    t.verifyTrue(all(isnan(s.elasticity(:,2))));
    h=[.4,.2,.1]'; f=1+2*h.^2;
    r=shm.validation.convergenceReview(h,f,.1,1);
    t.verifyEqual(r.observedOrder,2,'AbsTol',1e-12);
    t.verifyEqual(r.richardsonLimit,1,'AbsTol',1e-12);
    t.verifyTrue(r.converged);
end
