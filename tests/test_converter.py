import pytest

from keyboard_layout_converter import convert_text, detect_direction


def test_english_to_persian_example():
    assert convert_text("sghl") == "سلام"


def test_persian_to_english_example():
    assert convert_text("سلام") == "sghl"


def test_unmapped_characters_are_preserved():
    assert convert_text("hello! 123") == "اثممخ! 123"


def test_extras_convert_digits_and_question_mark():
    assert convert_text("123?", extras=True) == "۱۲۳؟"
    assert convert_text("۱۲۳؟", extras=True) == "123?"


def test_direction_detection():
    assert detect_direction("سلام") == "fa_to_en"
    assert detect_direction("hello") == "en_to_fa"
    assert detect_direction("helloسلام") == "fa_to_en"
    assert detect_direction("سلامhello") == "en_to_fa"


def test_mixed_text_switches_direction_in_the_middle():
    assert convert_text("sghlسلام") == "سلامsghl"
    assert convert_text("سلامsghl") == "sghlسلام"
    assert convert_text("sghl سلام") == "سلام sghl"
    assert convert_text("سلام sghl") == "sghl سلام"


def test_extra_digits_follow_the_language_of_their_section():
    assert convert_text("sghl123سلام", extras=True) == "سلام۱۲۳sghl"
    assert convert_text("سلام۱۲۳sghl", extras=True) == "sghl123سلام"


def test_conversion_uses_automatic_direction_only():
    with pytest.raises(TypeError):
        convert_text("test", "en_to_fa")


def test_modern_gui_module_imports_when_dependency_is_installed():
    pytest.importorskip("customtkinter")
    import modern_gui

    assert callable(modern_gui.main)


def test_modern_gui_color_interpolation():
    pytest.importorskip("customtkinter")
    from modern_gui import ConverterApp

    assert ConverterApp._mix_color("#000000", "#FFFFFF", 0.5) == "#808080"
    assert ConverterApp._mix_color("#112233", "#112233", 0.7) == "#112233"
