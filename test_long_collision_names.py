import os
from pathlib import Path
import pytest
from organize_files import safe_move

@pytest.mark.parametrize('dry',[False,True])
@pytest.mark.parametrize('stem',['a'*251,'é'*125])
def test_long_collision_names_fit_filesystem_without_overwriting(tmp_path,dry,stem):
    src=tmp_path/(stem+'.txt');dest=tmp_path/'Documents';dest.mkdir()
    try:src.write_text('new');(dest/src.name).write_text('old')
    except OSError:pytest.skip('filesystem does not support this source basename')
    action=safe_move(src,dest,dry_run=dry)
    target=Path(action['destination'])
    assert len(os.fsencode(target.name))<=255 and target.suffix=='.txt' and '(1)' in target.name
    assert (dest/src.name).read_text()=='old'
    if dry:assert src.read_text()=='new' and not target.exists()
    else:assert target.read_text()=='new' and not src.exists()


def test_windows_unicode_extension_is_measured_in_utf16_units(tmp_path,monkeypatch):
    import organize_files as m
    monkeypatch.setattr(m,'_WINDOWS_FILENAMES',True)
    source=Path('a.'+'界'*100)
    candidate=m.collision_name(source,tmp_path,1)
    assert candidate.name=='a(1).'+'界'*100
    assert m._filename_units(candidate.name)==105


def test_windows_astral_characters_consume_two_units_without_splitting(tmp_path,monkeypatch):
    import organize_files as m
    monkeypatch.setattr(m,'_WINDOWS_FILENAMES',True)
    candidate=m.collision_name(Path('😀'*130+'.txt'),tmp_path,1)
    assert m._filename_units(candidate.name)<=255 and candidate.suffix=='.txt'
    assert candidate.name.endswith('(1).txt')
