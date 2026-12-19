function validateAndEncode(base,name,evidenceOnly)
% Independent SI inventory arithmetic plus actual saved-frame encoding.
source=fullfile(base,'08_fluent_cases',name);
state=jsondecode(fileread(fullfile(source,'execution.json')));g=state.geometry;
proof=jsondecode(fileread(fullfile(base,'14_numerical_verification',name+"_acceptance.json")));
if nargin<3,evidenceOnly=false;end
if evidenceOnly
    evidence=jsondecode(fileread(fullfile(base,'14_numerical_verification',name+"_evidence_animation.json")));
    assert(strcmp(evidence.status,'TRACEABILITY_PASSED'),'capsule:Traceability','Actual transient evidence failed');
else
    assert(strcmp(proof.release_animation_acceptance,'PASSED'),'capsule:Gate','Release gate failed');
end
C=readtable(fullfile(source,'cell_inventory.csv'));H=readtable(fullfile(source,'monitor_history.csv'));
depth=g.equivalent_depth_m;v0=sum(C.area_m2.*C.alpha_initial)*depth;
vf=sum(C.area_m2.*C.alpha_final)*depth;vc=sum(C.area_m2.*C.alpha_final.*C.is_core)*depth;
vr=sum(C.area_m2.*C.alpha_final.*C.is_crack)*depth;
assert(abs(v0/H.total_liquid_m3(1)-1)<1e-10);
assert(abs(vf/H.total_liquid_m3(end)-1)<1e-10);
assert(abs(vc/H.capsule_liquid_m3(end)-1)<1e-10);
assert(abs(vr/H.crack_liquid_m3(end)-1)<1e-10);
assert(abs(pi*g.Ri_m^2*depth/g.spherical_core_volume_m3-1)<1e-14);
F=readmatrix(fullfile(source,'liquid_flux.out'),NumHeaderLines=3,FileType='text');
net=sum(sum(F(:,2:end)))*state.configuration.dt*depth/970;
balance=abs(vf-v0-net)/v0;assert(balance<=.001,'capsule:Mass','Native inventory/flux balance failed');
out=fullfile(base,'13_matlab_validation',name);assert(~isfolder(out),'capsule:Immutable','Comparison exists');mkdir(out);
% Infinite-reservoir slit is a separate ideal reference. It is not an exact
% solution of this finite 2D capsule, entrance and gas-replacement problem.
ideal=sqrt(g.aperture_m*.032*cos(pi/3)/(3*.004)*H.physical_time_s);
T=table(H.physical_time_s,H.equivalent_crack_liquid_length_m,ideal,VariableNames={'time_s','Fluent_equivalent_occupied_crack_length_m','ideal_infinite_reservoir_slit_reference_m'});
writetable(T,fullfile(out,'analytical_reference.csv'));
fig=figure(Visible='off',Position=[50 50 1200 500]);
tiledlayout(1,2);
nexttile;plot(H.physical_time_s*1e6,H.equivalent_crack_liquid_length_m*1e6,'LineWidth',1.5);hold on;plot(H.physical_time_s*1e6,ideal*1e6,'--','LineWidth',1.5);
xlabel('Physical time [microseconds]');ylabel('Length [micrometres]');legend('Finite-capsule CFD: volume/aperture/depth','Ideal reservoir slit reference',Location='northwest');title('Different assumptions: no exact-agreement claim');grid on;
nexttile;plot(H.physical_time_s*1e6,H.capsule_liquid_m3/v0*100,'LineWidth',1.5);hold on;plot(H.physical_time_s*1e6,H.crack_liquid_m3/v0*100,'LineWidth',1.5);legend('Core','Crack');xlabel('Physical time [microseconds]');ylabel('Liquid / initial inventory [%]');title('Independent native-field inventory integration');grid on;
exportgraphics(fig,fullfile(out,'MATLAB_inventory_and_reference.png'),Resolution=300);exportgraphics(fig,fullfile(out,'MATLAB_inventory_and_reference.pdf'),ContentType='vector');close(fig);
video=fullfile(base,'12_animation_videos',name);frames=jsondecode(fileread(fullfile(video,'frame_to_time.json')));
labels=struct('CFD01','straight','CFD02','zigzag','CFD03','curved','CFD04','random','CFD05','branched');
suffix="";if evidenceOnly,suffix="_DIAGNOSTIC";end
filename=fullfile(video,"fluent_capsule_release_"+labels.(g.case_id)+suffix+".mp4");assert(~isfile(filename),'capsule:Immutable','Video exists');
writer=VideoWriter(filename,'MPEG-4');writer.FrameRate=4;writer.Quality=95;open(writer);
for k=1:numel(frames),im=imread(fullfile(base,frames(k).frame));assert(size(im,1)==1080 && size(im,2)==1920);writeVideo(writer,im);end
close(writer);reader=VideoReader(filename);count=0;first=[];last=[];
while hasFrame(reader),last=readFrame(reader);count=count+1;if count==1,first=last;end,end
assert(count==numel(frames) && count>=11);assert(any(first(:)~=last(:)));
result=struct('execution_id',name,'date_utc',char(datetime('now',TimeZone='UTC')),'matlab',version,'software_scope','Independent inventory arithmetic and video readback; no experimental validation',...
'initial_liquid_m3',v0,'final_liquid_m3',vf,'final_core_liquid_m3',vc,'final_crack_liquid_m3',vr,'mass_balance_relative',balance,...
'analytical_comparison_scope','Ideal straight reservoir slit reference only; finite capsule geometry has different pressure/resistance; no exact agreement gate',...
'frame_count',count,'width',reader.Width,'height',reader.Height,'frame_rate',reader.FrameRate,'playback_duration_s',reader.Duration,'physical_end_time_s',H.physical_time_s(end),'video',filename,'passed',true);
result.evidence_only=evidenceOnly;result.numerical_prediction_accepted=false;result.original_release_gate=proof.release_animation_acceptance;
fid=fopen(fullfile(out,'MATLAB_VALIDATION_AND_VIDEO.json'),'w');assert(fid>=0);cleanup=onCleanup(@()fclose(fid));fprintf(fid,'%s',jsonencode(result,PrettyPrint=true));
end
