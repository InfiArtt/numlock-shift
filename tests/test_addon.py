"""Checks that run without NVDA: the plugin's rules, versions and the built package."""

import importlib.util
import sys
import types
import zipfile
from pathlib import Path

import pytest

import build_addon

ROOT = Path(__file__).resolve().parent.parent
PLUGIN = ROOT / "addon" / "globalPlugins" / "numLockShift.py"

VK = {
    "VK_INSERT": 45,
    "VK_END": 35,
    "VK_DOWN": 40,
    "VK_NEXT": 34,
    "VK_LEFT": 37,
    "VK_CLEAR": 12,
    "VK_RIGHT": 39,
    "VK_HOME": 36,
    "VK_UP": 38,
    "VK_PRIOR": 33,
    "VK_DELETE": 46,
    "VK_NUMLOCK": 144,
    "VK_CAPITAL": 20,
}


class FakeGesture:
    def __init__(self, vkCode, isExtended=False, modifierNames=()):
        self.vkCode, self.isExtended, self.modifierNames = vkCode, isExtended, list(modifierNames)
        self.sent = False

    def send(self):
        self.sent = True


@pytest.fixture
def nvda(monkeypatch):
    """Stand-ins for the NVDA modules the plugin uses, and the plugin loaded with them."""
    state = types.SimpleNamespace(numLock=True)

    winUser = types.ModuleType("winUser")
    for name, value in VK.items():
        setattr(winUser, name, value)
    winUser.getKeyState = lambda vk: 1 if vk == VK["VK_NUMLOCK"] and state.numLock else 0

    keyboardHandler = types.ModuleType("keyboardHandler")
    keyboardHandler.KeyboardInputGesture = FakeGesture

    def isNVDAModifierKey(vkCode, extended):
        return (vkCode == VK["VK_INSERT"] and not extended) or vkCode == VK["VK_CAPITAL"]

    keyboardHandler.isNVDAModifierKey = isNVDAModifierKey

    globalPluginHandler = types.ModuleType("globalPluginHandler")

    class GlobalPlugin:
        def getScript(self, gesture):
            return "NVDA's own"

        def terminate(self):
            pass

    globalPluginHandler.GlobalPlugin = GlobalPlugin

    for name, module in {
        "winUser": winUser,
        "keyboardHandler": keyboardHandler,
        "globalPluginHandler": globalPluginHandler,
    }.items():
        monkeypatch.setitem(sys.modules, name, module)
    spec = importlib.util.spec_from_file_location("numLockShift", PLUGIN)
    plugin_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(plugin_module)
    plugin = plugin_module.GlobalPlugin()
    yield types.SimpleNamespace(plugin=plugin, state=state, keyboardHandler=keyboardHandler, original=isNVDAModifierKey)
    plugin.terminate()


def test_shift_and_the_pad_go_to_the_program_with_num_lock_on(nvda):
    for name in ("VK_END", "VK_DOWN", "VK_NEXT", "VK_LEFT", "VK_CLEAR", "VK_RIGHT", "VK_HOME", "VK_UP", "VK_PRIOR"):
        gesture = FakeGesture(VK[name])
        script = nvda.plugin.getScript(gesture)
        assert script == nvda.plugin.script_toProgram, name
        script(gesture)
        assert gesture.sent, name


def test_numpad_0_and_the_dot_go_to_the_program_too(nvda):
    for name in ("VK_INSERT", "VK_DELETE"):
        assert nvda.plugin.getScript(FakeGesture(VK[name])) == nvda.plugin.script_toProgram, name


def test_the_pad_is_nvdas_with_num_lock_off(nvda):
    nvda.state.numLock = False
    assert nvda.plugin.getScript(FakeGesture(VK["VK_END"])) == "NVDA's own"
    assert nvda.keyboardHandler.isNVDAModifierKey(VK["VK_INSERT"], False)


def test_the_arrow_keys_of_their_own_stay_nvdas(nvda):
    assert nvda.plugin.getScript(FakeGesture(VK["VK_LEFT"], isExtended=True)) == "NVDA's own"


def test_with_the_nvda_key_it_stays_nvdas(nvda):
    assert nvda.plugin.getScript(FakeGesture(VK["VK_END"], modifierNames=["NVDA"])) == "NVDA's own"


def test_numpad_insert_is_not_the_nvda_key_with_num_lock_on(nvda):
    isKey = nvda.keyboardHandler.isNVDAModifierKey
    assert not isKey(VK["VK_INSERT"], False)
    assert isKey(VK["VK_CAPITAL"], False), "Caps Lock as the NVDA key is left alone"


def test_the_original_comes_back_when_the_plugin_stops(nvda):
    nvda.plugin.terminate()
    assert nvda.keyboardHandler.isNVDAModifierKey is nvda.original


def test_changelog_has_the_manifest_version():
    version = build_addon.read_manifest()["version"].strip('"')
    assert f"## [{version}]" in (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")


def test_build_contains_the_add_on(tmp_path, monkeypatch):
    monkeypatch.setattr(build_addon, "DIST_DIR", tmp_path)
    with zipfile.ZipFile(build_addon.build()) as archive:
        names = set(archive.namelist())
    for name in (
        "manifest.ini",
        "globalPlugins/numLockShift.py",
        "doc/en/readme.html",
        "doc/id/readme.html",
        "COPYING.txt",
    ):
        assert name in names, name
    assert "ruff.toml" not in names
