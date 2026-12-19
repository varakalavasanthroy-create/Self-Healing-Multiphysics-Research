from pathlib import Path
import stat
import zipfile
import pytest
from shc.literature_inventory import archive_audit, document_record, duplicate_groups, member_issues


@pytest.mark.parametrize('name', ['../escape.pdf', '/root.pdf', 'C:/escape.pdf', '..\\escape.pdf', 'x/file:ads'])
def test_archive_paths_rejected(name):
    assert 'UNSAFE_PATH' in member_issues(zipfile.ZipInfo(name))


def test_symlink_and_bomb_rejected():
    i = zipfile.ZipInfo('ok.pdf');i.external_attr = (stat.S_IFLNK | 0o777) << 16
    assert 'SYMLINK' in member_issues(i)
    i.external_attr=0;i.file_size=100000;i.compress_size=1
    assert 'COMPRESSION_RATIO_BUDGET' in member_issues(i)


def test_metadata_audit_never_extracts_or_executes(tmp_path):
    p=tmp_path/'papers.zip'
    with zipfile.ZipFile(p,'w') as z:
        z.writestr('../outside.py','raise RuntimeError("must never run")')
        z.writestr('nested.zip',b'not a valid inner zip')
    result=archive_audit(p)
    assert result['status']=='BLOCKED' and result['members_extracted']==result['members_executed']==0
    assert result['nested_archives']==['nested.zip'] and not (tmp_path/'outside.py').exists()


def test_ids_identify_actual_content_not_filename(tmp_path):
    a=tmp_path/'a.pdf';b=tmp_path/'b.txt';a.write_bytes(b'%PDF-test');b.write_bytes(a.read_bytes())
    first=document_record(a,'TEST');second=document_record(b,'TEST')
    assert first['document_id']==second['document_id']
    assert duplicate_groups([first,second])[0]['copies']==2
    a.write_bytes(b'<!doctype html>not a PDF')
    assert document_record(a,'TEST')['detected_type']=='HTML'
