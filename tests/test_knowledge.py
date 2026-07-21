from pathlib import Path

from backend.knowledge import KnowledgeBase, _chunks


def test_markdown_is_chunked_by_second_level_heading() -> None:
    parsed = _chunks("# Guide\n\n## Billing\nInvoice help.\n\n## Coverage\nSignal help.", "guide.md")
    assert [item[0] for item in parsed] == ["kb-billing", "kb-coverage"]


def test_markdown_without_sections_becomes_one_chunk() -> None:
    parsed = _chunks("# Small Guide\nA single body.", "guide.md")
    assert parsed == [("kb-small-guide", "Small Guide", "# Small Guide\nA single body.", "guide.md")]


def test_rebuild_and_search(tmp_path: Path) -> None:
    source = tmp_path / "kb.md"
    source.write_text("# Help\n\n## Billing\nInvoice disputes need verification.\n", encoding="utf-8")
    knowledge = KnowledgeBase(tmp_path / "knowledge.db", source)
    assert knowledge.rebuild() == 1
    results = knowledge.search("invoice dispute")
    assert len(results) == 1
    assert results[0].evidence_id == "kb-billing"
    knowledge.close()


def test_search_deduplicates_terms(tmp_path: Path) -> None:
    source = tmp_path / "kb.md"
    source.write_text("# Help\n\n## Network\nNetwork coverage and signal details.\n", encoding="utf-8")
    knowledge = KnowledgeBase(tmp_path / "knowledge.db", source)
    knowledge.rebuild()
    assert len(knowledge.search("network network network")) == 1
    knowledge.close()


def test_stop_word_only_query_returns_no_results(tmp_path: Path) -> None:
    source = tmp_path / "kb.md"
    source.write_text("# Help\n\n## Network\nCoverage details.\n", encoding="utf-8")
    knowledge = KnowledgeBase(tmp_path / "knowledge.db", source)
    knowledge.rebuild()
    assert knowledge.search("the and with") == []
    knowledge.close()


def test_empty_knowledge_file_builds_zero_chunks(tmp_path: Path) -> None:
    source = tmp_path / "kb.md"
    source.write_text("", encoding="utf-8")
    knowledge = KnowledgeBase(tmp_path / "knowledge.db", source)
    assert knowledge.rebuild() == 0
    assert knowledge.count() == 0
    knowledge.close()
