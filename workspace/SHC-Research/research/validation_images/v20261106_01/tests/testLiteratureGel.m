function tests=testLiteratureGel
    tests=functiontests(localfunctions);
end
function setupOnce(t)
    pkg=fileparts(fileparts(mfilename('fullpath')));addpath(fullfile(pkg,'scripts'));
    t.TestData.data=readtable(fullfile(pkg,'literature_data','ACS2025_gel_text_points.csv'));
end
function testPublishedTimeConversion(t)
    a=t.TestData.data;verifyEqual(t,a.gel_time_s(string(a.id)=="GC004_T55"),19.7*60,'AbsTol',1e-12);
end
function testPositiveArrheniusSlope(t)
    r=literatureGelBenchmark(t.TestData.data,"SI");verifyGreaterThan(t,r.estimatedEa_J_mol,0);
    verifyGreaterThan(t,r.sourcePredicted_s,1182);
end
function testHeldOutNotHidden(t)
    r=literatureGelBenchmark(t.TestData.data,"SI");verifyGreaterThan(t,r.heldOutRelativeError,.1);
    verifyGreaterThan(t,r.sourceRelativeDiscrepancy,.1);
end
function testNoUnidentifiedConversion(t)
    r=literatureGelBenchmark(t.TestData.data,"SI");verifyTrue(t,all(isnan([r.alpha,r.gelConversion,r.viscosityHistory])));
end
function testBadUnits(t)
    verifyError(t,@()literatureGelBenchmark(t.TestData.data,"Celsius_minutes"),'lit:Units');
end
function testBadInput(t)
    d=t.TestData.data;d.temperature_K(1)=NaN;
    verifyError(t,@()literatureGelBenchmark(d,"SI"),'lit:Domain');
end
