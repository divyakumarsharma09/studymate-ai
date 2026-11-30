from backend.rag.chunker import chunk_pages, split_text


def test_short_text_is_one_chunk():
    assert split_text("Hello world") == ["Hello world"]


def test_empty_text_gives_no_chunks():
    assert split_text("") == []


def test_chunks_respect_the_size_limit():
    chunks = split_text("word " * 1000, chunk_size=200, overlap=50)
    assert len(chunks) > 1
    assert all(len(chunk) <= 200 for chunk in chunks)


def test_chunks_overlap():
    text = " ".join(f"w{i}" for i in range(300))
    chunks = split_text(text, chunk_size=200, overlap=50)
    last_words = chunks[0].split()[-3:]
    assert all(word in chunks[1] for word in last_words)


def test_chunk_pages_keep_page_numbers():
    pages = [{"page": 1, "text": "alpha " * 300}, {"page": 2, "text": "beta " * 300}]
    chunks = chunk_pages(pages)
    assert {chunk["page"] for chunk in chunks} == {1, 2}
    assert all(chunk["page"] == 1 for chunk in chunks if "alpha" in chunk["text"])