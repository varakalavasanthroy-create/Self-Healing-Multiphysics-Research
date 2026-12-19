function encodePixelReplay(base)
% Encode only the declared native-pixel PNG sequence. No solver-field creation.
folder=fullfile(base,'12_animation_videos','native_pixel_diagnostic_v1');
rows=jsondecode(fileread(fullfile(folder,'FRAME_TO_DAT.json')));
output=fullfile(folder,'fluent_capsule_release_straight_DIAGNOSTIC.mp4');
assert(~isfile(output));assert(numel(rows)==31);
w=VideoWriter(output,'MPEG-4');w.FrameRate=4;w.Quality=95;open(w);
for i=1:numel(rows),writeVideo(w,imread(fullfile(base,rows(i).frame)));end
close(w);r=VideoReader(output);errors=zeros(numel(rows),1);
for i=1:numel(rows)
    assert(hasFrame(r));decoded=double(readFrame(r));source=double(imread(fullfile(base,rows(i).frame)));
    assert(isequal(size(decoded),size(source)));errors(i)=mean(abs(decoded(:)-source(:)));
end
assert(~hasFrame(r));result=struct('software',version,'source_case','CFD01_L0_A07',...
    'frames',numel(rows),'mean_abs_rgb_error_limit',3,'maximum_frame_mean_rgb_error',max(errors),...
    'encoding_passed',all(errors<=3),'numerical_prediction_accepted',false,'original_resolution_gate','FAILED',...
    'physical_end_time_s',rows(end).physical_time_s,'video',output);
fid=fopen(fullfile(folder,'VIDEO_VERIFICATION.json'),'w');assert(fid>=0);c=onCleanup(@()fclose(fid));
fprintf(fid,'%s',jsonencode(result,PrettyPrint=true));assert(result.encoding_passed);
end
