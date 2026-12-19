function encodeNativeEvidence(base,name)
% Encodes labelled native Fluent PNGs, without replotting any solver field.
folder=fullfile(base,'12_animation_videos',name);frames=jsondecode(fileread(fullfile(folder,'native_frame_to_time.json')));
output=fullfile(folder,'fluent_capsule_release_straight_NATIVE_DIAGNOSTIC.mp4');assert(~isfile(output));
w=VideoWriter(output,'MPEG-4');w.FrameRate=4;w.Quality=95;open(w);
for k=1:numel(frames),im=imread(fullfile(base,frames(k).frame));assert(size(im,1)==1080 && size(im,2)==1920);writeVideo(w,im);end
close(w);r=VideoReader(output);count=0;while hasFrame(r),readFrame(r);count=count+1;end
assert(count==numel(frames) && count>=11);
result=struct('execution_id',name,'software',version,'date_utc',char(datetime('now',TimeZone='UTC')),'source','Unmodified native Fluent image pixels plus text in blank margins; no re-plotted or generated fluid field','frames',count,'width',r.Width,'height',r.Height,'frame_rate',r.FrameRate,'playback_seconds',r.Duration,'physical_end_time_s',frames(end).physical_time_s,'video',output,'passed',true,'numerical_prediction_accepted',false);
fid=fopen(fullfile(folder,'NATIVE_VIDEO_VERIFICATION.json'),'w');assert(fid>=0);cleanup=onCleanup(@()fclose(fid));fprintf(fid,'%s',jsonencode(result,PrettyPrint=true));
end
