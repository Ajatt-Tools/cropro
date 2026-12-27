from types import SimpleNamespace
from unittest.mock import Mock

import aqt
import pytest
from aqt.qt import QApplication, QMenu


@pytest.mark.parametrize(
    "view_name, in_browser, text, expected",
    [
        ("EditorWebView", True, "selected text", "selected text"),
        ("NewEditorWebView", True, "selected text", "selected text"),
        ("NewEditorWebView", True, "", None),
        ("NewEditorWebView", False, "selected text", None),
        (None, False, "", None),
    ],
)
def test_editor_lookup_action(monkeypatch, view_name, in_browser, text, expected):
    from cropro import config
    from run.mock_config import NoAnkiConfig

    monkeypatch.setattr(config, "config", NoAnkiConfig(), raising=False)
    mw = Mock()
    mw.addonManager.addonsFolder.return_value = "cropro"
    monkeypatch.setattr(aqt, "mw", mw)
    monkeypatch.setenv("QT_QPA_PLATFORM", "offscreen")
    app = QApplication.instance() or QApplication([])
    from cropro import cropro

    search_for = Mock()
    window = SimpleNamespace(search_for=search_for)
    window._add_lookup_action = cropro.CroProMainWindow._add_lookup_action.__get__(window)
    view = SimpleNamespace()
    if view_name:
        monkeypatch.setattr(cropro, view_name, SimpleNamespace)
        parent = Mock(spec=cropro.Browser) if in_browser else object()
        view.editor = SimpleNamespace(parentWindow=parent)
        view.selectedText = Mock(return_value=text)
    else:
        view = object()

    menu = QMenu()
    cropro.CroProMainWindow.setup_editor_context_menu(window, view, menu)
    if expected is None:
        assert not menu.actions()
    else:
        (action,) = menu.actions()
        action.trigger()
        search_for.assert_called_once_with(expected)
    assert app is QApplication.instance()
