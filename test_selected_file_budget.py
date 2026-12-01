import json
import pytest
from organize_files import main

@pytest.mark.parametrize('dry',[False,True])
def test_oversized_batch_preserves_sources_and_existing_report(tmp_path,dry):
    (tmp_path/'a.txt').write_text('a');(tmp_path/'b.txt').write_text('b')
    report=tmp_path/'audit.json';report.write_text('old')
    assert main([str(tmp_path),'--max-files','1','--report-json',str(report)]+(['--dry-run'] if dry else []))==1
    assert (tmp_path/'a.txt').read_text()=='a' and (tmp_path/'b.txt').read_text()=='b'
    assert report.read_text()=='old' and not (tmp_path/'Documents').exists()

def test_budget_counts_selected_categories_and_excludes_report(tmp_path):
    (tmp_path/'a.txt').write_text('a');(tmp_path/'b.png').write_text('b')
    report=tmp_path/'audit.json';report.write_text('old')
    assert main([str(tmp_path),'--max-files','1','--category','Documents','--report-json',str(report),'--dry-run'])==0
    assert json.loads(report.read_text())['summary']['total']==1

def test_zero_budget_allows_empty_batch_and_rejects_negative(tmp_path):
    assert main([str(tmp_path),'--max-files','0'])==0
    with pytest.raises(SystemExit) as exc:main([str(tmp_path),'--max-files','-1'])
    assert exc.value.code==2
