function inspect_saved_arrays(reportRoot, runRoot)
% Read the saved v7.3 structure and numeric datasets without loading objects.
    result = cell(0,8);
    phases = [0:5,7:11,13:18];
    for phase = phases
        source = fullfile(runRoot,sprintf('phase_%02d',phase),'phase_results.mat');
        metadata = h5info(source);
        for k=1:numel(metadata.Groups)
            group=metadata.Groups(k);
            if strcmp(group.Name,'/result')
                visit(group,source,phase);
            end
        end
        for k=1:numel(metadata.Datasets)
            ds=metadata.Datasets(k);
            if strcmp(ds.Name,'result')
                addArray(ds,'/result',source,phase);
            end
        end
    end
    headers={'phase','file','hdf5_field','stored_dimensions','stored_class','finite_count','min','max'};
    T=cell2table(result,VariableNames=headers);
    writetable(T,fullfile(reportRoot,'SAVED_MAT_ARRAY_INDEX.csv'));
    file=fullfile(runRoot,'phase_04','phase_results.mat');
    r=h5read(file,'/result/shell/field/radius');
    t=h5read(file,'/result/shell/field/theta');
    near=h5read(file,'/result/shell/field/maxPrincipal');
    far=h5read(file,'/result/remote/field/maxPrincipal');
    assert(isequal(size(r),size(t),size(near),size(far)));
    assert(isequal(t,h5read(file,'/result/remote/field/theta')));
    assert(isequal(r,h5read(file,'/result/remote/field/radius')));
    writetable(array2table([r(:),t(:),near(:),far(:)], ...
        VariableNames={'radius_m','theta_rad','local_peak_principal_Pa','remote_peak_principal_Pa'}), ...
        fullfile(reportRoot,'SAVED_SHELL_FIELDS.csv'));
    fprintf('%d saved array descriptors written\n',height(T));
    function visit(group,source,phase)
        for j=1:numel(group.Datasets)
            d=group.Datasets(j);
            addArray(d,[group.Name,'/',d.Name],source,phase);
        end
        for j=1:numel(group.Groups)
            visit(group.Groups(j),source,phase);
        end
    end
    function addArray(ds,name,source,phase)
        excluded='transport|capillary|fluid|wett|washburn|hydraulic|contactangle|viscosity|flow|massledger|neck|reservoir|pde|ansys|fluent|cfd';
        if ~isempty(regexpi(name,excluded,'once')),return;end
        ix=[];
        if isstruct(ds.Attributes)
            ix=find(strcmp({ds.Attributes.Name},'MATLAB_class'),1);
        end
        matlabClass='';
        if ~isempty(ix),matlabClass=char(ds.Attributes(ix).Value);end
        dims=ds.Dataspace.Size;
        count=NaN;lo=NaN;hi=NaN;
        numbers={'double','single','int8','int16','int32','int64','uint8','uint16','uint32','uint64'};
        if any(strcmp(matlabClass,numbers)) && prod(dims)<=1e6
            try
                data=h5read(source,name);
                if isnumeric(data)&&isreal(data)
                    valid=data(isfinite(data));
                    count=numel(valid);
                    if count>0,lo=double(min(valid));hi=double(max(valid));end
                end
            catch
                % Metadata remains available for unsupported storage.
            end
        end
        result(end+1,:)={phase,string(fullfile(sprintf('phase_%02d',phase),'phase_results.mat')), ...
            string(name),string(mat2str(dims)),string(matlabClass),count,lo,hi};
    end
end
