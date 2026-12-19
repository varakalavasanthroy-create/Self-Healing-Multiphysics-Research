function out=shcEvidenceCategory(records,required,formulationId,temperatureK)
%SHCEVIDENCECATEGORY Versioned stage evidence; labels never grant validation.
    assert(~isempty(required)&&isstruct(records),'shc:Evidence','Nonempty required fields must be declared.');
    validateattributes(temperatureK,{'double'},{'scalar','finite','positive'});
    missing=setdiff(string(required),string(fieldnames(records)));
    out=struct('category','NOT_IDENTIFIABLE','missing',missing,'scientificValidation','NOT_ESTABLISHED');
    if ~isempty(missing),return;end
    kinds=strings(numel(required),1);
    for j=1:numel(required)
        r=records.(required{j});
        needed={'value','unit','formulationId','temperatureRangeK','provenance'};
        assert(all(isfield(r,needed)),'shc:Evidence','Incomplete evidence record.');
        validateattributes(r.value,{'double'},{'scalar','real','finite'});
        assert(strlength(string(r.unit))>0&&string(r.formulationId)==string(formulationId), ...
            'shc:EvidenceDomain','Units/formulation mismatch.');
        assert(numel(r.temperatureRangeK)==2&&all(isfinite(r.temperatureRangeK))&& ...
            temperatureK>=r.temperatureRangeK(1)&&temperatureK<=r.temperatureRangeK(2), ...
            'shc:EvidenceDomain','Temperature outside evidence domain.');
        kinds(j)=string(r.provenance);
        assert(any(kinds(j)==["ASSUMED","SYNTHETIC","MEASURED","LITERATURE"]),'shc:Evidence','Unknown provenance.');
        if any(kinds(j)==["MEASURED","LITERATURE"])
            assert(all(isfield(r,{'evidencePath','evidenceSHA256'}))&&isfile(r.evidencePath), ...
                'shc:Evidence','A source artifact is required.');
            fid=fopen(r.evidencePath,'rb'); assert(fid>=0); cleanup=onCleanup(@()fclose(fid));
            bytes=fread(fid,Inf,'*uint8');clear cleanup;
            md=java.security.MessageDigest.getInstance('SHA-256');md.update(bytes);
            digest=lower(reshape(dec2hex(typecast(md.digest(),'uint8'),2).',1,[]));
            assert(strcmpi(digest,r.evidenceSHA256),'shc:Evidence','Evidence checksum mismatch.');
        end
    end
    if any(kinds=="SYNTHETIC"),out.category='SYNTHETIC_DEMONSTRATION';
    elseif any(kinds=="ASSUMED"),out.category='CONDITIONAL_ASSUMED_INPUTS';
    elseif all(kinds=="MEASURED"),out.category='CALCULATED_MEASURED_INPUTS';
    else,out.category='CALCULATED_LITERATURE_INPUTS';end
end
