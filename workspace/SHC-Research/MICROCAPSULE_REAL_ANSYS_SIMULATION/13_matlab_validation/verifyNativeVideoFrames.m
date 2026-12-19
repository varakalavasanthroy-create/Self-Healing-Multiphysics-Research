function verifyNativeVideoFrames(base,out)
% Read-only encoding correspondence check; no numerical simulation or rendering.
% Prespecified encoding tolerance: mean RGB error <= 3/255 per frame.
% This is an image-compression QA limit, not a physical-model acceptance limit.
assert(~isfile(fullfile(out,'VIDEO_PIXEL_VERIFICATION.json')));
items=jsondecode(fileread(fullfile(base,'12_animation_videos','CFD01_L0_A07','native_frame_to_time.json')));
video=fullfile(base,'12_animation_videos','CFD01_L0_A07','fluent_capsule_release_straight_NATIVE_DIAGNOSTIC.mp4');
r=VideoReader(video);n=numel(items);mae=zeros(n,1);rmse=mae;psnr=mae;times=mae;steps=mae;
for k=1:n
    assert(hasFrame(r),'Missing encoded frame');
    decoded=readFrame(r);original=imread(fullfile(base,items(k).frame));
    assert(isequal(size(decoded),size(original)),'Image dimensions differ');
    delta=double(decoded)-double(original);mae(k)=mean(abs(delta(:)));
    rmse(k)=sqrt(mean(delta(:).^2));psnr(k)=20*log10(255/max(rmse(k),eps));
    times(k)=items(k).physical_time_s;steps(k)=items(k).step;
end
assert(~hasFrame(r),'Unexpected additional encoded frame');
assert(n==31 && all(diff(times)>0));
passed=all(mae<=3);
result=table((1:n)',steps,times,mae,rmse,psnr,mae<=3,...
    VariableNames={'video_frame_1based','source_step','physical_time_s','mean_abs_rgb_error','rms_rgb_error','psnr_dB','encoding_passed'});
writetable(result,fullfile(out,'VIDEO_FRAME_PIXEL_COMPARISON.csv'));
meta=struct('software',version,'execution_utc',char(datetime('now',TimeZone='UTC')),...
    'video',video,'frames',n,'width',r.Width,'height',r.Height,'fps',r.FrameRate,...
    'frame_order','Sequential decoded frame k compared directly with declared source PNG k; no seeking or interpolation',...
    'maximum_mean_abs_rgb_error',max(mae),'minimum_psnr_dB',min(psnr),...
    'prespecified_mean_abs_rgb_error_limit',3,'passed',passed,...
    'scope','Video encoding correspondence only; does not establish discretization accuracy or physical validation');
fid=fopen(fullfile(out,'VIDEO_PIXEL_VERIFICATION.json'),'w');assert(fid>=0);
cleanup=onCleanup(@()fclose(fid));fprintf(fid,'%s',jsonencode(meta,PrettyPrint=true));
assert(passed,'Video encoding correspondence tolerance exceeded');
end
