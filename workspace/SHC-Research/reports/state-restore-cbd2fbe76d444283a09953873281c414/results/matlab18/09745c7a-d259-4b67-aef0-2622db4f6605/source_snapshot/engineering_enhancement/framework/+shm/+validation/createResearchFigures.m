function paths=createResearchFigures(runDirectory,pdeDirectory)
%CREATERESEARCHFIGURES Export scientific PNG/SVG plots from executed CSV data.
% Does not create observations, refit coefficients or substitute for validation.
    directory=fullfile(runDirectory,'figures'); if ~isfolder(directory), mkdir(directory); end
    cases=readtable(fullfile(runDirectory,'seven_mode_cases.csv'),VariableNamingRule='preserve');
    names=replace(string(cases{:,1}),"_","–");
    f=figure('Visible','off','Color','w','Position',[100,100,1100,850]);
    tiledlayout(3,1,'TileSpacing','compact');
    nexttile; bar(cases.sampledPeakTensile_Pa/1e6,'FaceColor',[.15,.35,.55]);
    ylabel('Sampled shell peak (MPa)'); title('Equal-G loading families: locally uniform three-region model');
    xticks(1:7);xticklabels(names);grid on;
    nexttile; bar(cases.assumedWeibullPf,'FaceColor',[.55,.3,.15]);
    ylabel('Conditional Weibull probability');xticks(1:7);xticklabels(names);grid on;
    title('Assumed failure parameters; probabilities are not calibrated measurements');
    nexttile; bar(100*cases.conditionalFillingFraction,'FaceColor',[.15,.5,.4]);
    ylabel('Conditional target filling (%)');xticks(1:7);xticklabels(names);grid on;
    title('Conditional on rupture; smooth pure-shear faces have no accessible slit');
    saveFigure(f,'seven_mode_comparison');

    profile=readtable(fullfile(runDirectory,'aperture_discretization_convergence.csv'));
    mesh=readtable(fullfile(pdeDirectory,'corrected_observable_mesh_convergence.csv'));
    reference=readtable(fullfile(pdeDirectory,'corrected_observable_comparison.csv'));
    f=figure('Visible','off','Color','w','Position',[100,100,1150,450]);
    tiledlayout(1,2,'TileSpacing','compact');
    nexttile;loglog(profile.levels,profile.error,'o-','LineWidth',1.5);grid on;
    xlabel('Aperture profile nodes');ylabel('Arrival-time relative error');
    title('Piecewise-linear profile vs exact tapered-slot time');
    nexttile;semilogy(mesh.meshScale,abs(mesh.peakShellStress-reference.analyticalValue(1))/reference.analyticalValue(1),'o-', ...
        mesh.meshScale,abs(mesh.interfaceC0-reference.analyticalValue(4))/abs(reference.analyticalValue(4)),'s-', ...
        mesh.meshScale,abs(mesh.interfaceC2-reference.analyticalValue(5))/abs(reference.analyticalValue(5)),'^-','LineWidth',1.3);
    set(gca,'XDir','reverse');grid on;xlabel('Shell element size / thickness');ylabel('Relative difference');
    legend('Peak stress','C_0 at r=b','C_2 at r=b','Location','best');
    title({'Actual PDE Toolbox cross-check';'No ANSYS execution'});
    saveFigure(f,'numerical_convergence');

    cure=readtable(fullfile(runDirectory,'synthetic_cure_recovery.csv'));
    f=figure('Visible','off','Color','w','Position',[100,100,1150,450]);
    tiledlayout(1,2,'TileSpacing','compact');
    nexttile;plot(cure.time_s,cure.syntheticROMPConversion,cure.time_s,cure.syntheticNetwork,'LineWidth',1.6);
    grid on;xlabel('Time (s)');ylabel('State');legend('ROMP conversion','Network index','Location','best');
    title('SYNTHETIC reaction-integration example');
    nexttile;plot(cure.time_s,[cure.etaGI,cure.etaGII,cure.etaGIII],'LineWidth',1.6);
    grid on;xlabel('Time (s)');ylabel('Fracture-energy recovery ratio');legend('Mode I','Mode II','Mode III','Location','best');
    title({'SYNTHETIC area/energy hypothesis';'No material calibration'});
    saveFigure(f,'synthetic_cure_recovery');
    paths=string({fullfile(directory,'seven_mode_comparison.png'), ...
        fullfile(directory,'numerical_convergence.png'),fullfile(directory,'synthetic_cure_recovery.png')});

    function saveFigure(fig,name)
        axesList=findall(fig,'Type','axes');
        set(axesList,'FontSize',11,'Color','w','XColor',[.12,.12,.12], ...
            'YColor',[.12,.12,.12],'GridColor',[.65,.65,.65],'GridAlpha',.3);
        set(findall(fig,'Type','text'),'Color',[.1,.1,.1]);
        legends=findall(fig,'Type','legend');
        set(legends,'Color','w','TextColor',[.1,.1,.1],'EdgeColor',[.7,.7,.7]);
        palette=[.1,.35,.6;.75,.3,.1;.2,.5,.3];
        for ai=1:numel(axesList)
            lines=flipud(findall(axesList(ai),'Type','line'));
            for li=1:numel(lines),set(lines(li),'Color',palette(mod(li-1,3)+1,:));end
        end
        exportgraphics(fig,fullfile(directory,[name,'.png']),'Resolution',180);
        print(fig,fullfile(directory,[name,'.svg']),'-dsvg');close(fig);
    end
end
