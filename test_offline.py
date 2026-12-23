from cvmate.chunker import check_faithful, strip_contact
from cvmate.chunks import from_strings
from cvmate.cv_builder import build_cv
from cvmate.cv_reader import CVReadError, extract_text


def test_types():
    chunks = from_strings(["Project: X", "Skills: Python", "Hello"])
    types = [c["type"] for c in chunks]
    assert types == ["project", "skills", "other"]


def test_faithful():
    source = "Reduced MAE to 410 MW using Python"
    chunks = [{"text": source}, {"text": "Reduced MAE to 400 MW using Python"}]
    kept, warnings = check_faithful(chunks, source)
    assert len(kept) == 1
    assert len(warnings) == 1


def test_strip_contact():
    result = strip_contact("a@b.com +20 101 234 5678 | 2020 - 2024")
    assert "a@b.com" not in result
    assert "5678" not in result
    assert "2020 - 2024" in result


def test_builder_and_reader():
    data = {"name": "Sara Example", "skills": "Python, pandas, NumPy " * 10}
    text = extract_text(build_cv(data), "cv.docx")
    assert "Sara Example" in text
    assert "TECHNICAL SKILLS" in text
    assert "PROJECTS" not in text


def test_reader_rejects_short_file():
    try:
        extract_text(b"short", "cv.txt")
    except CVReadError:
        return
    assert False, "a very short file should be rejected"


if __name__ == "__main__":
    tests = [
        test_types,
        test_faithful,
        test_strip_contact,
        test_builder_and_reader,
        test_reader_rejects_short_file,
    ]
    for test in tests:
        test()
        print("OK", test.__name__)
    print("All offline tests passed.")
    