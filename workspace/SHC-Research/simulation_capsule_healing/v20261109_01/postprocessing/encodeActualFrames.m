function encodeActualFrames(folder)
% Existing MATLAB Windows MPEG-4 encoder. No synthetic frame interpolation.
files=dir(fullfile(folder,'frames','frame_*.png'));assert(numel(files)>1,'No native frame sequence');
target=fullfile(folder,'computed_capillary.mp4');assert(~isfile(target),'Do not overwrite video');
writer=VideoWriter(target,'MPEG-4');writer.FrameRate=4;writer.Quality=95;open(writer);
try
 for k=1:numel(files)
  image=imread(fullfile(files(k).folder,files(k).name));assert(size(image,1)==1080&&size(image,2)==1920,'Unexpected frame size');writeVideo(writer,image);
 end
 close(writer);
catch err
 close(writer);rethrow(err);
end
reader=VideoReader(target);count=0;while hasFrame(reader),frame=readFrame(reader);assert(all(size(frame,1:2)==[1080,1920]));count=count+1;end
assert(count==numel(files),'Encoded video frame count differs');
meta=struct('execution_id','capsule_healing_20261109_01','date',char(datetime('now','TimeZone','UTC')),'matlab',version,...
 'input_frames',numel(files),'decoded_frames',count,'width',reader.Width,'height',reader.Height,...
 'frame_rate',reader.FrameRate,'playback_duration_s',reader.Duration,'passed',true,...
 'classification','ACTUAL_NATIVE_FIELDS_SYNTHETIC_FIXTURE_NOT_CAPSULE_RELEASE');
fid=fopen(fullfile(folder,'mp4_verification.json'),'w');fwrite(fid,jsonencode(meta,PrettyPrint=true));fclose(fid);
end
