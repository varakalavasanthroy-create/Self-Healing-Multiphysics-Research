function matlab_composite_trace()
% Independently check the exact quadratic trace and composite native quadrature.
here = fileparts(mfilename('fullpath'));
nodes = [eye(3); .5 .5 0; 0 .5 .5; .5 0 .5];
gauss = [2/3 1/6 1/6; 1/6 2/3 1/6; 1/6 1/6 2/3];
assert(isequal(tri6(nodes), eye(6)));
% Analytical integral of Ni*Nj normalized by parent triangle area.
% Each monomial barycentric moment is
% 2*a!*b!*c!/(a+b+c+2)!.
mass = [6 -1 -1 0 -4 0; -1 6 -1 0 0 -4; -1 -1 6 -4 0 0; ...
    0 0 -4 32 16 16; -4 0 0 16 32 16; 0 -4 0 16 16 32]/180;
assert(abs(sum(mass,'all')-1) < 1e-14 && min(eig(mass)) > 0);
trial = reshape(sin((1:18)*.39), 6, 3);
virtual = reshape(cos((1:18)*.31), 6, 3);
triangles = reshape(eye(3), 3, 3, 1);
levelRecords = cell(1,4);
for level = 0:3
    count = size(triangles,3);
    operator = zeros(3*count,6);
    reproduction = 0;
    area = 0;
    for facet = 1:count
        triangle = triangles(:,:,facet);
        rows = 3*(facet-1)+(1:3);
        operator(rows,:) = tri6(gauss*triangle);
        transfer = tri6(nodes*triangle);
        actual = tri6(gauss)*(transfer*trial);
        expected = operator(rows,:)*trial;
        reproduction = max(reproduction,max(abs(actual-expected),[],'all'));
        np = nodes*triangle;
        assert(max(abs(transfer*nodes(:,2:3)-np(:,2:3)),[],'all') < 1e-14);
        basis = triangle(2:3,2:3)-triangle(1,2:3);
        area = area + abs(det(basis));
    end
    assert(abs(area-1) < 1e-13);
    gram = (operator'*operator)/size(operator,1);
    spectrum = sort(eig(gram,mass)).';
    rankValue = sum(spectrum > 1e-10);
    assert(rankValue == 6 || (level == 0 && rankValue == 3));
    gradient = operator'*(operator*trial)/size(operator,1);
    workTransferred = sum(virtual.*gradient,'all');
    workAtPoints = sum((operator*virtual).*(operator*trial),'all')/size(operator,1);
    workDifference = abs(workTransferred-workAtPoints);
    assert(reproduction < 2e-14 && workDifference < 1e-14);
    constraint = [-transfer eye(6)];
    singular = svd(constraint).';
    assert(sum(singular > 1e-12) == 6);
    residual = max(abs(constraint*[trial(:,1);transfer*trial(:,1)]));
    assert(residual < 1e-14);
    levelRecords{level+1} = struct('uniform_subdivision_level',level, ...
        'child_triangles',count,'integration_points',size(operator,1), ...
        'local_trace_rank',rankValue, ...
        'generalized_Gram_eigenvalues_vs_exact_L2_mass',spectrum, ...
        'max_relative_Gram_energy_operator_error',max(abs(spectrum-1)), ...
        'polynomial_reproduction_max_abs_error',reproduction, ...
        'virtual_work_difference',workDifference, ...
        'scaled_CE_example_singular_values',singular, ...
        'constant_and_rotation_trace_preserved',true);
    children = zeros(3,3,4*count);
    for facet = 1:count
        triangle = triangles(:,:,facet);
        a = triangle(1,:); b = triangle(2,:); c = triangle(3,:);
        ab = (a+b)/2; bc = (b+c)/2; ca = (c+a)/2;
        children(:,:,4*(facet-1)+1) = [a;ab;ca];
        children(:,:,4*(facet-1)+2) = [ab;b;bc];
        children(:,:,4*(facet-1)+3) = [ca;bc;c];
        children(:,:,4*(facet-1)+4) = [ab;bc;ca];
    end
    triangles = children;
end
levels = [levelRecords{:}];
python = jsondecode(fileread(fullfile(here,'..','verification','COMPOSITE_TRACE_ALGEBRA.json')));
maxSpectrumDifference = 0;
for index = 1:4
    assert(levels(index).local_trace_rank == python.levels(index).local_trace_rank);
    difference = max(abs(levels(index).generalized_Gram_eigenvalues_vs_exact_L2_mass(:) ...
        - python.levels(index).generalized_Gram_eigenvalues_vs_exact_L2_mass(:)));
    maxSpectrumDifference = max(maxSpectrumDifference,difference);
end
assert(maxSpectrumDifference < 1e-10);
record = struct('status','PASS_MATLAB_COMPOSITE_TRACE_INDEPENDENT_REFERENCE', ...
    'matlab_version',version(),'exact_mass_method','Analytical TRI6 polynomial integral', ...
    'levels',levels,'maximum_MATLAB_Python_eigenvalue_difference',maxSpectrumDifference, ...
    'local_subdivision_first_below_1pct_energy_operator_error',2, ...
    'scope','Local linear trace integration and virtual work. Assembled nonlinear G01 stability, physical fracture and material calibration remain outside this calculation.');
file = fullfile(here,'MATLAB_COMPOSITE_TRACE.json');
assert(~isfile(file));
fid = fopen(file,'wt');
assert(fid > 0);
clean = onCleanup(@() fclose(fid));
fprintf(fid,'%s\n',jsonencode(record,PrettyPrint=true));
fig = figure('Visible','off','Color','w');
semilogy([levels.child_triangles],[levels.max_relative_Gram_energy_operator_error]*100,'o-', ...
    'LineWidth',1.7,'MarkerSize',7);
xlabel('Child triangles per original quadratic facet');
ylabel('Maximum virgin energy operator error (%)');
title('Composite integration of the unchanged quadratic trace');
grid on;
exportgraphics(fig,fullfile(here,'MATLAB_COMPOSITE_ENERGY_ERROR.png'),'Resolution',220);
close(fig);
disp(jsonencode(record));
end

function values = tri6(l)
values = [l.*(2*l-1),4*l.*l(:,[2 3 1])];
end
