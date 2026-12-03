from pathlib import Path
import pytest
import organize_files as m

@pytest.mark.parametrize('dry',[False,True])
def test_candidate_budget_preserves_sources_and_occupied_targets(tmp_path,dry):
    src=tmp_path/'a.txt';src.write_text('source');dest=tmp_path/'Documents';dest.mkdir()
    for name in ['a.txt','a(1).txt']:(dest/name).write_text('old')
    with pytest.raises(ValueError,match='budget'):m.safe_move(src,dest,dry_run=dry,max_collisions=1)
    assert src.read_text()=='source' and (dest/'a(1).txt').read_text()=='old' and not (dest/'a(2).txt').exists()

def test_zero_budget_allows_collision_free_move(tmp_path):
    src=tmp_path/'a.txt';src.write_text('source')
    assert m.safe_move(src,tmp_path/'Documents',max_collisions=0)['status']=='moved'

def test_late_collision_uses_same_budget(tmp_path,monkeypatch):
    src=tmp_path/'a.txt';src.write_text('source');dest=tmp_path/'Documents';dest.mkdir();(dest/'a.txt').write_text('old')
    def race(source,target):raise FileExistsError('raced')
    monkeypatch.setattr(m,'_move_no_replace',race)
    with pytest.raises(ValueError,match='budget'):m.safe_move(src,dest,max_collisions=1)
    assert src.read_text()=='source'
