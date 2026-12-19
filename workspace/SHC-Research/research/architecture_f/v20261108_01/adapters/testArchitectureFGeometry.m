function tests = testArchitectureFGeometry
tests = functiontests(localfunctions);
end
function test_correctedValue(testCase)
g=architectureFGeometry(180e-6,1.8e-6,.1);
verifyEqual(testCase,g.cell_side_m,312.5638247206827e-6,'RelTol',2e-14);
verifyEqual(testCase,g.recovered_capsule_volume_fraction,.1,'AbsTol',1e-14);
end
function test_radiusAndVolume(testCase)
g=architectureFGeometry(180e-6,1.8e-6,.1);
verifyEqual(testCase,g.outer_radius_m-g.inner_radius_m,1.8e-6,'AbsTol',1e-19);
verifyEqual(testCase,g.core_volume_m3+g.shell_volume_m3,g.capsule_volume_m3,'RelTol',1e-13);
end
function test_unitsAndScaling(testCase)
a=architectureFGeometry(.180*1e-3,.0018*1e-3,.1);
b=architectureFGeometry(360e-6,3.6e-6,.1);
verifyEqual(testCase,b.cell_side_m/a.cell_side_m,2,'RelTol',1e-14);
verifyEqual(testCase,b.core_volume_m3/a.core_volume_m3,8,'RelTol',1e-14);
end
function test_rejectsConsumedCore(testCase)
verifyError(testCase,@()architectureFGeometry(180e-6,90e-6,.1),'SHC:Core');
end
function test_rejectsTouchingCube(testCase)
verifyError(testCase,@()architectureFGeometry(180e-6,1.8e-6,pi/6),'SHC:Containment');
end
function test_diluteVolumeFraction(testCase)
a=architectureFGeometry(180e-6,1.8e-6,.05);
b=architectureFGeometry(180e-6,1.8e-6,.1);
verifyEqual(testCase,a.cell_side_m/b.cell_side_m,2^(1/3),'RelTol',1e-14);
end
