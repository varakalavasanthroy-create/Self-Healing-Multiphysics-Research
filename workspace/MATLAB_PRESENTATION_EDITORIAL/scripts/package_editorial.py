"""Package the deck, review receipts and reproducible source scripts."""
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

root = Path(__file__).resolve().parents[1]
optimized = root.parent / 'MATLAB_PRESENTATION_OPTIMIZED'
deliverables = (
    'MATLAB_Self_Healing_15_Stage_Editorial.pptx',
    'MATLAB_Self_Healing_15_Stage_Editorial.pdf',
    'Editorial_15_Slide_Preview.png',
    'Editorial_Tool_Run_Report.md',
    'Presentation_Quality_Report.md',
    'Approved_Editorial_Changes.json',
    'Editorial_Quality_Checks.json',
)
source_records = (
    'Equation_Figure_Mapping_Optimized.csv',
    'Figure_Source_Manifest.json',
    'Presentation_Optimization_Audit.md',
)

archive = root / 'MATLAB_Presentation_Editorial_Package.zip'
with ZipFile(archive, 'w', ZIP_DEFLATED, compresslevel=7) as package:
    for name in deliverables:
        package.write(root / name, name)
    for path in sorted((root / 'scripts').iterdir()):
        if path.is_file():
            package.write(path, path.relative_to(root))
    incomplete_outputs = {'kevin_native_output.txt', 'kevin_native_choices.json'}
    for path in sorted((root / 'editorial_runs').iterdir()):
        if path.is_file() and path.suffix in {'.json', '.txt', '.yaml'} and path.name not in incomplete_outputs:
            package.write(path, path.relative_to(root))
    for name in source_records:
        package.write(optimized / name, f'source_mapping/{name}')

with ZipFile(archive) as package:
    assert package.testzip() is None
    for name in deliverables:
        assert package.read(name) == (root / name).read_bytes(), name
    print(f'Verified {len(package.namelist())} files in {archive.name}.')
