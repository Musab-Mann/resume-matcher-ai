import pytest

from matcher.taxonomy.normalizer import extract_skills


def test_extracts_python_and_alias():
    result = extract_skills("Python3 developer")
    assert result["canonical_skills"] == ["python"]
    assert result["matched_aliases"] == ["Python3"]


def test_nodejs_alias_normalizes_to_node_js():
    result = extract_skills("Worked with NodeJS")
    assert result["canonical_skills"] == ["node.js"]
    assert result["matched_aliases"] == ["NodeJS"]


def test_node_js_with_dot_matches():
    assert extract_skills("Node.js APIs")["canonical_skills"] == ["node.js"]


def test_scikit_learn_alias_matches():
    assert extract_skills("Used sklearn for classification")["canonical_skills"] == ["scikit-learn"]


def test_cpp_punctuation_skill_matches():
    assert extract_skills("C++ development")["canonical_skills"] == ["cpp"]


def test_csharp_punctuation_skill_matches():
    assert extract_skills("Built services in C#")["canonical_skills"] == ["csharp"]


def test_dotnet_alias_matches():
    # .NET is included as a recognized alias for the .NET platform.
    from matcher.taxonomy.normalizer import _load_taxonomy
    assert ".net" in [a.casefold() for a in _load_taxonomy()["dotnet"]]
    assert extract_skills("Built APIs with .NET")["canonical_skills"] == ["dotnet"]


def test_go_does_not_match_google_or_good():
    result = extract_skills("Google Sheets and good leadership")
    assert "go" not in result["canonical_skills"]


def test_go_matches_standalone_word():
    assert extract_skills("Backend services in Go")["canonical_skills"] == ["go"]


def test_r_does_not_match_react():
    result = extract_skills("React frontend development")
    assert "r" not in result["canonical_skills"]
    assert "react" in result["canonical_skills"]


def test_r_matches_standalone_language_token():
    assert extract_skills("Statistical analysis using R")["canonical_skills"] == ["r"]


def test_java_does_not_match_javascript():
    result = extract_skills("JavaScript and TypeScript")
    assert "java" not in result["canonical_skills"]
    assert "javascript" in result["canonical_skills"]


def test_duplicate_aliases_produce_unique_canonical_skill():
    result = extract_skills("Python, python3, PY")
    assert result["canonical_skills"] == ["python"]


def test_raw_aliases_keep_original_spelling():
    result = extract_skills("NodeJS and sklearn")
    assert result["matched_aliases"] == ["NodeJS", "sklearn"]


def test_raw_aliases_deduplicate_case_insensitively():
    result = extract_skills("Python and PYTHON")
    assert result["matched_aliases"] == ["Python"]


def test_empty_text_returns_empty_lists():
    assert extract_skills("") == {"canonical_skills": [], "matched_aliases": []}


def test_whitespace_text_returns_empty_lists():
    assert extract_skills("   \n\t ") == {"canonical_skills": [], "matched_aliases": []}


def test_unrelated_text_returns_empty_lists():
    assert extract_skills("Strong communication and team leadership") == {
        "canonical_skills": [], "matched_aliases": []
    }


def test_multiple_categories_are_sorted_and_unique():
    result = extract_skills("Docker, Python, React, AWS, PostgreSQL")
    assert result["canonical_skills"] == [
        "aws", "docker", "postgresql", "python", "react"
    ]


def test_skill_names_inside_larger_words_do_not_match():
    result = extract_skills("ReactNative and Pythonista")
    assert result["canonical_skills"] == []


def test_non_string_input_raises_type_error():
    with pytest.raises(TypeError):
        extract_skills(None)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("C++ and C#", ["cpp", "csharp"]),
        (".NET and Node.js", ["dotnet", "node.js"]),
        ("Vue 3 and scikit learn", ["scikit-learn", "vue.js"]),
        ("Golang with Kubernetes", ["go", "kubernetes"]),
    ],
)
def test_punctuation_and_multiword_aliases(text, expected):
    assert extract_skills(text)["canonical_skills"] == expected
