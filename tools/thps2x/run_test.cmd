@echo off
cd /d "F:\recomp\Aggressive Inline\aggro-royale\build-menu\Release"
set RECOMP_MODS=F:\recomp\Aggressive Inline\thps2x-test\!levels-menu;F:\recomp\Aggressive Inline\thps2x-test\mod
set AR_SCENE_LOG=1
set RECOMP_FOCUS_PAUSE=0
"F:\recomp\Aggressive Inline\aggro-royale\build-menu\Release\aggro_royale.exe" > "F:\recomp\Aggressive Inline\thps2x-test\hand.log" 2>&1
