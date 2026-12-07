import re


# app/tools/search_tool.py

KNOWLEDGE_BASE = [
    {"title": "Agentic AI", "content": "AI agents use tools, reasoning and planning to accomplish tasks."},
    {"title": "Machine Learning", "content": "Machine learning enables systems to learn patterns from data."},
    {"title": "Python", "content": "Python is a programming language widely used in AI and automation."},
]


def search_information(query: str) -> list:
    """Search the local knowledge base using a keyword."""
    if not isinstance(query, str) or not query.strip():
        raise ValueError("Search query cannot be empty")
    query_terms = set(re.findall(r"\w+", query.casefold()))
    return [
        dict(item)
        for item in KNOWLEDGE_BASE
        if query_terms
        & set(re.findall(r"\w+", f"{item['title']} {item['content']}".casefold()))
    ]
