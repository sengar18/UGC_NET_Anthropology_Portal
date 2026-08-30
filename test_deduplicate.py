import pytest
from deduplicate import normalize_text

def test_normalize_text_lowercasing():
    assert normalize_text("Hello World") == "hello world"

def test_normalize_text_html_tags():
    assert normalize_text("<p>Hello</p> <b>World</b>") == "hello world"
    assert normalize_text("<div>Some text<br/></div>") == "some text"

def test_normalize_text_punctuation():
    assert normalize_text("Hello, World!") == "hello world"
    assert normalize_text("Wait... what?") == "wait what"

def test_normalize_text_whitespace():
    assert normalize_text("Hello    World") == "hello world"
    assert normalize_text("Hello\nWorld\t!") == "hello world"

def test_normalize_text_combined():
    text = "  <p>Hello,   <b>World!</b></p>  \n"
    assert normalize_text(text) == "hello world"

def test_normalize_text_edge_cases():
    assert normalize_text("") == ""
    assert normalize_text("<p></p>") == ""
    assert normalize_text("...,,!!") == ""
    assert normalize_text("   \n\t  ") == ""
