from pathlib import Path
import sys
import pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "server"))
from helpers import validate_video, validate_metadata, require_confirmation

def test_metadata_private():
    assert validate_metadata("my title", "description", "private", ["a"])["privacy"] == "private"

@pytest.mark.parametrize("visibility", ["PRIVATE", "anyone", "publicish", ""])
def test_bad_visibility(visibility):
    if visibility == "PRIVATE":
        assert validate_metadata("x", "", visibility, None)["privacy"] == "private"
    else:
        with pytest.raises(ValueError):
            validate_metadata("x", "", visibility, None)

def test_video_file(tmp_path):
    video=tmp_path/"test.mp4"; video.write_bytes(b"mock")
    assert validate_video(str(video))["size_bytes"]==4

def test_upload_guard():
    with pytest.raises(ValueError):require_confirmation(False,"c1","c1","upload")
    with pytest.raises(ValueError):require_confirmation(True,"wrong","c1","upload")
    require_confirmation(True,"c1","c1","upload")
