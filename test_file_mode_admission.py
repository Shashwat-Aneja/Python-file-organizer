import pytest
import organize_files as m

@pytest.mark.parametrize('flag',['dry_run','include_sizes'])
@pytest.mark.parametrize('value',['false',0,None])
def test_bad_move_modes_preserve_source_before_filesystem_side_effects(tmp_path,flag,value):
    source=tmp_path/'input.txt';source.write_text('original');destination=tmp_path/'Documents'
    with pytest.raises(ValueError,match=flag):m.safe_move(source,destination,**{flag:value})
    assert source.read_text()=='original' and not destination.exists()

@pytest.mark.parametrize('flag',['include_hidden','recursive'])
def test_bad_discovery_modes_rejected_before_directory_access(tmp_path,flag,monkeypatch):
    monkeypatch.setattr(m,'discover_paths',lambda *a,**kw:pytest.fail('reject before discovery'))
    with pytest.raises(ValueError,match=flag):m.scan_and_group(tmp_path,**{flag:'false'})
