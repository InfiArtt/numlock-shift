# Num Lock Shift fix (2026-12-02), for NVDA 2025.1 and later.
#
# With Num Lock on, the number pad is the program's, all of it. But Windows
# turns Shift and a number pad key into the key the pad has with Num Lock
# off, and lets go of Shift first: Shift and numpad 1 comes as End, Shift
# and numpad 4 as Left, Shift and numpad 0 as Insert. NVDA hears exactly
# what it hears with Num Lock off: "numpad1" runs a review cursor command,
# and numpad Insert is taken as the NVDA key. The program never gets them.
#
# Here, while Num Lock is on:
#   - the pad's keys (not extended: the arrow and Insert keys of their own
#     are) go to the program, as they would without NVDA;
#   - numpad Insert is not the NVDA key (keyboardHandler.isNVDAModifierKey
#     is asked by its module name, for the key events and for gestures).
# With Num Lock off nothing changes: the pad is NVDA's, numpad Insert its key.
#
# Global plugins are asked before app modules and NVDA's own commands
# (scriptHandler._yieldObjectsForFindScript), so getScript here comes first.

import globalPluginHandler
import keyboardHandler
import winUser

# the pad's keys as Windows sends them with Num Lock off or Shift held
_PAD = {
	winUser.VK_INSERT,
	winUser.VK_END,
	winUser.VK_DOWN,
	winUser.VK_NEXT,
	winUser.VK_LEFT,
	winUser.VK_CLEAR,
	winUser.VK_RIGHT,
	winUser.VK_HOME,
	winUser.VK_UP,
	winUser.VK_PRIOR,
	winUser.VK_DELETE,
}


def _numLockOn():
	return bool(winUser.getKeyState(winUser.VK_NUMLOCK) & 1)


def _withNVDAKey(gesture):
	# modifierNames calls the NVDA key "NVDA"
	return any(name.lower() == "nvda" for name in gesture.modifierNames)


class GlobalPlugin(globalPluginHandler.GlobalPlugin):
	def __init__(self, *args, **kwargs):
		super().__init__(*args, **kwargs)
		self._isNVDAModifierKey = keyboardHandler.isNVDAModifierKey
		original = self._isNVDAModifierKey

		def isNVDAModifierKey(vkCode, extended):
			if vkCode == winUser.VK_INSERT and not extended and _numLockOn():
				return False  # Shift and numpad 0 with Num Lock on: the program's
			return original(vkCode, extended)

		keyboardHandler.isNVDAModifierKey = isNVDAModifierKey

	def terminate(self):
		keyboardHandler.isNVDAModifierKey = self._isNVDAModifierKey
		super().terminate()

	def getScript(self, gesture):
		if (
			isinstance(gesture, keyboardHandler.KeyboardInputGesture)
			and not gesture.isExtended
			and gesture.vkCode in _PAD
			and not _withNVDAKey(gesture)
			and _numLockOn()
		):
			return self.script_toProgram
		return super().getScript(gesture)

	def script_toProgram(self, gesture):
		gesture.send()
