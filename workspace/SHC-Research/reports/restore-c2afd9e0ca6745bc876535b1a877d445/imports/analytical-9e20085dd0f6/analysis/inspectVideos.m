function info = inspectVideos()
    root = fileparts(fileparts(mfilename('fullpath')));
    files = dir(fullfile(root,'06_computational_workflow','visualizations','animations','*.mp4'));
    out = fullfile(root,'analysis','video_frames');
    if ~isfolder(out), mkdir(out); end
    info = struct([]);
    for i=1:numel(files)
        v = VideoReader(fullfile(files(i).folder,files(i).name));
        info(i).name=files(i).name;
        info(i).duration=v.Duration;
        info(i).width=v.Width;
        info(i).height=v.Height;
        info(i).frameRate=v.FrameRate;
        info(i).framesRead=0;
        while hasFrame(v)
            frame=readFrame(v);
            info(i).framesRead=info(i).framesRead+1;
            if info(i).framesRead==1 || info(i).framesRead==round(v.Duration*v.FrameRate/2)
                imwrite(frame,fullfile(out,sprintf('%02d_%03d.png',i,info(i).framesRead)));
            end
        end
        imwrite(frame,fullfile(out,sprintf('%02d_final.png',i)));
    end
    fid=fopen(fullfile(root,'analysis','video_metadata.json'),'w');
    closeFile=onCleanup(@() fclose(fid));
    fprintf(fid,'%s',jsonencode(info));
end
