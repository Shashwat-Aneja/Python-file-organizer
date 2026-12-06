from pathlib import Path
import pytest
import organize_files as m

@pytest.mark.parametrize('name',['exclude_extensions','exclude_directories'])
@pytest.mark.parametrize('value',['txt',{'txt':True},[None],[''],['a/b'],['a\\b'],['a\x00']])
def test_invalid_exclusions_do_not_discover_or_move(name,value,tmp_path,monkeypatch):
    source=tmp_path/'a.txt';source.write_text('keep')
    monkeypatch.setattr(m,'discover_paths',lambda *a,**kw:pytest.fail('reject before discovery'))
    with pytest.raises(ValueError,match=name):m.scan_and_group(tmp_path,**{name:value})
    assert source.read_text()=='keep'

def test_literal_collections_keep_existing_exclusion_semantics(tmp_path):
    (tmp_path/'a.txt').write_text('text');(tmp_path/'b.py').write_text('code');(tmp_path/'temp').mkdir();(tmp_path/'temp'/'c.py').write_text('private')
    groups=m.scan_and_group(tmp_path,recursive=True,exclude_extensions={'.TXT'},exclude_directories=('temp',))
    assert [p.name for paths in groups.values() for p in paths]==['b.py']
