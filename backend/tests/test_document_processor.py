from app.services.document_processor import chunk_text, clean_text

def test_clean_text():
    assert clean_text("hello   world\n\n\nnext") == "hello world\n\nnext"

def test_chunk_text_empty():
    assert chunk_text("   ") == []

def test_chunk_text_preserves_content():
    result = chunk_text("one two three four", size=12, overlap=3)
    assert result
    assert "one" in result[0]
