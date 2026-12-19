"""Archive the finished deliverables and the inputs needed for a layout rebuild."""
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile
import json

from inspect_inputs import OUT, sha


def main():
    files=[
        OUT/'README.md',
        OUT/'Presentation_Quality_Report.md',
        OUT/'Presentation_Contact_Sheet.png',
        OUT/'quality_checks/presentation_qc.json',
        OUT/'quality_checks/native_equations.json',
        OUT/'quality_checks/pdf_contact_sheet.jpg',
    ]
    for name in ('presentation','figures_extracted','figures_generated','source_mapping','rendered_slides','scripts'):
        files.extend(path for path in (OUT/name).iterdir() if path.is_file())
    target=OUT/'MATLAB_15_STAGE_PRESENTATION_Package.zip'
    with ZipFile(target,'w',ZIP_DEFLATED,compresslevel=4) as archive:
        for path in sorted(files):
            archive.write(path, OUT.name+'/'+path.relative_to(OUT).as_posix())
    report=json.loads((OUT/'quality_checks/presentation_qc.json').read_text(encoding='utf-8'))
    for ext in ('PPTX','PDF'):
        source,=(OUT/'presentation').glob('*.'+ext.lower())
        assert sha(source)==report[ext+'_sha256']
    with ZipFile(target) as archive:
        assert archive.testzip() is None and len(archive.namelist())==len(files)
    print(f'{target.name}: {len(files)} checked files, {target.stat().st_size / 1024**2:.1f} MiB.')


if __name__=='__main__':
    main()
