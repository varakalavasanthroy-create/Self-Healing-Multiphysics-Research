function report=runLiteratureImages(package,output)
%RUNLITERATUREIMAGES Execute documented literature consistency checks and plot.
    original=path;restore=onCleanup(@()path(original));addpath(fullfile(package,'scripts'));
    data=readtable(fullfile(package,'literature_data','ACS2025_gel_text_points.csv'));
    result=literatureGelBenchmark(data,"SI");
    tests=runtests(fullfile(package,'tests','testLiteratureGel.m'));
    assert(numel(tests)==6 && all([tests.Passed]) && ~any([tests.Incomplete]),'lit:Tests','Literature utility verification failed.');
    meta=jsondecode(fileread(fullfile(package,'RUN_CONTEXT.json')));
    report=struct('executionId',meta.execution_id,'executedAtUTC',char(datetime('now',TimeZone='UTC',Format="yyyy-MM-dd'T'HH:mm:ss'Z'")), ...
        'matlabVersion',version,'inputConfiguration',meta.input_configuration,'testsPassed',sum([tests.Passed]), ...
        'result',result,'physicalValidation','NOT_ESTABLISHED');
    fid=fopen(fullfile(output,'literature_gel_checks.json'),'w');assert(fid>=0);c=onCleanup(@()fclose(fid));fprintf(fid,'%s',jsonencode(report,PrettyPrint=true));clear c;
    fig=figure('Visible','off','Color','w','Position',[100,100,1300,650]);closer=onCleanup(@()close(fig));
    tiles=tiledlayout(fig,1,2,'TileSpacing','compact','Padding','compact');
    T=linspace(313.15,333.15,201);R=8.31446261815324;
    nexttile;plot(T-273.15,exp(result.logPrefactor_s+result.estimatedEa_J_mol/R./T)/60,'b-','LineWidth',2);hold on;
    idx=data.catalyst_mass_fraction==.0012 & string(data.role)=="calibration_endpoint";
    scatter(data.temperature_K(idx)-273.15,data.gel_time_s(idx)/60,70,'b','filled');
    scatter(50,result.heldOutReported_s/60,90,'r','filled');scatter(50,result.heldOutPredicted_s/60,90,'b','d');
    xlabel('Temperature (deg C)');ylabel('Crossover time (min)');grid on;
    title({'0.12 wt%: two endpoint reconstruction',sprintf('Text-point check error %.1f%%',100*result.heldOutRelativeError)});
    legend('Endpoint Arrhenius reconstruction','Calibration endpoints','Withheld textual point','Predicted at 50 C','Location','northeast');
    nexttile;pred=1182*exp(79300/R*(1./T-1/328.15));plot(T-273.15,pred/60,'Color',[.55,.2,.65],'LineWidth',2);hold on;
    scatter(55,19.7,70,[.55,.2,.65],'filled');scatter(50,70,90,'r','filled');
    xlabel('Temperature (deg C)');ylabel('Crossover time (min)');grid on;
    title({'0.04 wt%: published Ea and anchor',sprintf('Text-point discrepancy %.1f%%',100*result.sourceRelativeDiscrepancy)});
    legend('79.3 kJ/mol + 55 C anchor','Published anchor','Reported 50 C textual point','Location','northeast');
    title(tiles,'Published DCPD/second-generation Grubbs comparator: consistency check','FontWeight','bold');
    subtitle(tiles,'Madbouly et al. 2025, DOI 10.1021/acsomega.5c09864 | approximate text values; target conversion/recovery NOT calibrated');
    exportgraphics(fig,fullfile(package,'images','matlab_published_gel_consistency.png'),'Resolution',200);
end
