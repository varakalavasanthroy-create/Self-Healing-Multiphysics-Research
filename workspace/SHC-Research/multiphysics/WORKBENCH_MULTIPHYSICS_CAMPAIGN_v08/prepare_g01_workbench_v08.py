"""Reuse the exact G01 solid mesh member of the verified V07 Workbench archive."""
import hashlib
import json
from pathlib import Path
import shutil
from zipfile import ZipFile

HERE=Path(__file__).resolve().parent
V07=HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v07")
V03=HERE.with_name("WORKBENCH_MULTIPHYSICS_CAMPAIGN_v03")
ARCHIVE=V07/"G01_Mode_I_V07.wbpz"
SOURCE_NAME="G01_Mode_I_V07_files/import_files/G01_L0_native_solids.cdb"


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def main():
    manifest=json.loads((V07/"COMPLETION_01/NATIVE_COMPLETION_MANIFEST.json").read_text(encoding="utf-8"))
    assert sha(ARCHIVE)==manifest["workbench_archive"]["sha256"]
    historical=json.loads((V03/"G01_NATIVE_REVIEW/EXPORT_RECEIPT.json").read_text(encoding="utf-8"))
    packaged=HERE/"G01_L0_native_solids.cdb"
    with ZipFile(ARCHIVE) as z:
        assert "G01_Mode_I_V07.wbpj" in z.namelist()
        with z.open(SOURCE_NAME) as source, packaged.open("xb") as dest:
            shutil.copyfileobj(source,dest)
    assert sha(packaged)==historical["cdb_sha256"]
    report={"archive":manifest["workbench_archive"],"mesh_member":SOURCE_NAME,
            "verified_cdb_sha256":sha(packaged),"core_supported_in_import":False,
            "configuration":"Isolated lean Workbench project reusing the archived G01 mesh. The native analysis must verify an explicit cavity overlay prior to a solve."}
    with (HERE/"G01_ARCHIVE_INPUT_RECEIPT.json").open("x",encoding="utf-8") as f:
        json.dump(report,f,indent=2)


if __name__=="__main__":
    main()
