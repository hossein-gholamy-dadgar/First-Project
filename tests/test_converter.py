import pytest

from keyboard_layout_converter import convert_text, detect_direction


def test_english_to_persian_example():
    assert convert_text("sghl", "en_to_fa") == "سلام"


def test_persian_to_english_example():
    assert convert_text("سلام", "fa_to_en") == "sghl"


def test_unmapped_characters_are_preserved():
    assert convert_text("hello! 123", "en_to_fa") == "اثممخ! 123"


def test_extras_convert_digits_and_question_mark():
    assert convert_text("123?", "en_to_fa", extras=True) == "۱۲۳؟"
    assert convert_text("۱۲۳؟", "fa_to_en", extras=True) == "123?"


def test_direction_detection():
    assert detect_direction("سلام") == "fa_to_en"
    assert detect_direction("hello") == "en_to_fa"


def test_invalid_direction_raises_value_error():
    with pytest.raises(ValueError):
        convert_text("test", "auto")


def test_uploaded_gui_module_imports_without_opening_a_window():
    import keyboard_layout_converter_gui

    assert callable(keyboard_layout_converter_gui.main)


def test_modern_gui_module_imports_when_dependency_is_installed():
    pytest.importorskip("customtkinter")
    import modern_gui

    assert callable(modern_gui.main)


def test_modern_gui_color_interpolation():
    pytest.importorskip("customtkinter")
    from modern_gui import ConverterApp

    assert ConverterApp._mix_color("#000000", "#FFFFFF", 0.5) == "#808080"
    assert ConverterApp._mix_color("#112233", "#112233", 0.7) == "#112233"
