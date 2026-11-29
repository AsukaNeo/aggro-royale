"""Builds the Free Skate menu for the test mod only, leaving the repo's mods alone."""
import os, sys
sys.path.insert(0, r"F:\recomp\Aggressive Inline\aggro-royale\tools")
import build_level_menu as b
T = r"F:\recomp\Aggressive Inline\thps2x-test"
b.MODS = T
b.OUT = os.path.join(T, "!levels-menu")
b.main()
