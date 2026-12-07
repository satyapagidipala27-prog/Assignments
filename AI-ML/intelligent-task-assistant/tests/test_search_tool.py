from app.tools.search_tool import search_information


def test_search_retrieves_python_document_for_multiword_query():
    results = search_information("Python programming concepts")

    assert any(item["title"] == "Python" for item in results)
