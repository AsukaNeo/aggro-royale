cmake_minimum_required(VERSION 3.20)

# Aggro Royale: Aggressive Inline (Xbox, 2002), statically recompiled with
# xboxrecomp. The toolkit sits next to this folder (../xboxrecomp), and the
# game's code is lifted into src/recomp/gen/ by lift.sh from your own copy.
# That folder is never committed.

project(aggro_royale C)

set(CMAKE_C_STANDARD 11)
set(CMAKE_C_STANDARD_REQUIRED ON)
add_compile_definitions(WIN32_LEAN_AND_MEAN NOMINMAX)

set(XBOXRECOMP_DIR "${CMAKE_CURRENT_SOURCE_DIR}/../xboxrecomp" CACHE PATH
    "Path to the xboxrecomp toolkit (v0.19.0 with patches/ applied)")
add_subdirectory(${XBOXRECOMP_DIR} ${CMAKE_BINARY_DIR}/xboxrecomp)

# ── The game ────────────────────────────────────────────────────

# CONFIGURE_DEPENDS so a re-lift that adds or removes a file (an extra chunk,
# recomp_stubs_unresolved.c) is picked up without re-running cmake by hand;
# otherwise the new file is left out and shows up as unresolved externals.
file(GLOB RECOMP_GEN_SOURCES CONFIGURE_DEPENDS "src/recomp/gen/*.c")

add_executable(${PROJECT_NAME} WIN32
    src/main.c
    src/recomp_manual.c          # hand-written replacements for game functions
    src/game_check.c             # is this the supported default.xbe?
    src/game_import.c            # first-run setup from a disc image or folder
    src/tuning.c                 # tuning.ini and the Gameplay tab
    src/music.c                  # every song on, shuffle, now-playing card
    src/practice.c               # practice points: keep a spot, go back to it
    src/hud.c                    # hide HUD
    src/xiso.c                   # Xbox disc image reader
    src/prof_sampler.c           # sampling profiler, off unless RECOMP_PROF=1
    ${RECOMP_GEN_SOURCES}
)
target_include_directories(${PROJECT_NAME} PRIVATE
    ${CMAKE_CURRENT_SOURCE_DIR}/src
    ${CMAKE_CURRENT_SOURCE_DIR}/src/recomp
    ${XBOXRECOMP_DIR}/include
    # recomp_types.h, which the lifted code includes: a fresh lift
    # writes none, so a build from build.bat takes the toolkit's.
    ${XBOXRECOMP_DIR}/templates/runtime
)
target_link_libraries(${PROJECT_NAME} PRIVATE
    xboxrecomp
    d3d11 dxgi dxguid xinput winmm
    bcrypt                       # SHA-1 for the game check
    dbghelp                      # crash reports name the guest function that faulted
)
if(MSVC)
    # The generated files are huge: /bigobj for their section count.
    target_compile_options(${PROJECT_NAME} PRIVATE /bigobj /MP4)
    target_link_options(${PROJECT_NAME} PRIVATE /LARGEADDRESSAWARE /MAP)
endif()

# Window title prefix and settings file name (aggroroyale.ini).
target_compile_definitions(xbox_video PRIVATE RECOMP_APP_NAME="AggroRoyale")

# AR_RELEASE is the downloadable build (tools/make_release.py): it only looks
# for the game where a player keeps it, next to the exe or a folder they
# chose, and carries no path from the machine that built it. A dev build also
# falls back to the toolkit's game_files folder.
option(AR_RELEASE "Build for a downloadable release" OFF)
if(AR_RELEASE)
    target_compile_definitions(${PROJECT_NAME} PRIVATE AR_RELEASE=1)
else()
    file(TO_NATIVE_PATH "${XBOXRECOMP_DIR}/game_files" AR_FALLBACK_GAME_DIR_NATIVE)
    string(REPLACE "\\" "\\\\" AR_FALLBACK_GAME_DIR_C "${AR_FALLBACK_GAME_DIR_NATIVE}")
    target_compile_definitions(${PROJECT_NAME} PRIVATE
        AR_FALLBACK_GAME_DIR="${AR_FALLBACK_GAME_DIR_C}")
endif()

set(AR_VERSION "dev" CACHE STRING "Version shown on the launcher")
target_compile_definitions(${PROJECT_NAME} PRIVATE AR_VERSION="${AR_VERSION}")

# The art embedded in the exe: the F10 overlay's logo, and the launcher's
# title card and corner mark. The .rc gets absolute paths so rc.exe finds
# the PNGs whatever folder it runs in.
set(AR_OVERLAY_LOGO "${CMAKE_CURRENT_SOURCE_DIR}/assets/aggro-royale-logo.png")
set(AR_TITLE_CARD "${CMAKE_CURRENT_SOURCE_DIR}/assets/aggro-royale-wordmark.png")
set(AR_TITLE_MARK "${CMAKE_CURRENT_SOURCE_DIR}/assets/asukaneo-mark.png")
# The exe's icon and the settings menu's theme (RECOMP_ICON, RECOMP_THEME),
# and its version in the four numbers a VERSIONINFO takes: 0.9.1-beta is
# 0,9,1,0 and "dev" is 0,0,0,0.
set(AR_ICON "${CMAKE_CURRENT_SOURCE_DIR}/assets/aggro-royale.ico")
set(AR_THEME "${CMAKE_CURRENT_SOURCE_DIR}/assets/aggro-royale-theme.txt")
set(AR_DEFAULTS "${CMAKE_CURRENT_SOURCE_DIR}/assets/aggro-royale-defaults.ini")
set(AR_VERSION_RC "0,0,0,0")
if(AR_VERSION MATCHES "([0-9]+)\\.([0-9]+)\\.([0-9]+)")
    set(AR_VERSION_RC "${CMAKE_MATCH_1},${CMAKE_MATCH_2},${CMAKE_MATCH_3},0")
endif()
configure_file(src/aggro_royale.rc.in ${CMAKE_CURRENT_BINARY_DIR}/aggro_royale.rc @ONLY)
target_sources(${PROJECT_NAME} PRIVATE ${CMAKE_CURRENT_BINARY_DIR}/aggro_royale.rc)

# ── The setup ───────────────────────────────────────────────────

# aggro_setup.exe sets the game up from the player's copies, plus the BMX 2
# and BMX XXX levels and music if they have those. Plain C, no toolkit: it
# only reads and writes files.
add_executable(aggro_setup WIN32
    src/setup/setup.c
    src/setup/setup_src.c
    src/setup/zaxis.c
    src/setup/level_menu.c
    src/game_check.c
    src/game_import.c
    src/xiso.c
)
target_link_libraries(aggro_setup PRIVATE bcrypt)
target_compile_definitions(aggro_setup PRIVATE _CRT_SECURE_NO_WARNINGS)
if(MSVC)
    # No fused multiply-adds: the spawn heights must come out exactly as
    # tools/zaxis_port.py computes them.
    target_compile_options(aggro_setup PRIVATE /fp:precise /W3)
endif()

# ── Texture pack tools ──────────────────────────────────────────

# ddsdecode.exe decodes one mip of a DDS (BC7 included) to a PNG on the GPU,
# for tools/pcsx2_texpack.py, which turns a PCSX2 pack for the PS2 version
# into one of ours. A console tool, not part of the game.
add_executable(ddsdecode tools/ddsdecode.cpp)
target_link_libraries(ddsdecode PRIVATE d3d11 d3dcompiler windowscodecs ole32)

# texture_maps.txt beside the exe: which PS2 (PCSX2) HD pack image replaces
# each texture, so the player's own packs work as they are (texture_packs.cpp
# in the toolkit; made by tools/hdpack_match.py). The release zip takes it from
# assets/ too (tools/make_release.py).
add_custom_command(TARGET ${PROJECT_NAME} POST_BUILD
    COMMAND ${CMAKE_COMMAND} -E copy_if_different
        "${CMAKE_CURRENT_SOURCE_DIR}/assets/texture_maps.txt" "$<TARGET_FILE_DIR:${PROJECT_NAME}>/texture_maps.txt")
# hud_textures.txt beside the exe: the HUD and menu textures HUD and menu
# upscaling redraws with Super-xBR (keys only, no images; [hud1] in the
# toolkit). The release zip takes it from assets/ too.
add_custom_command(TARGET ${PROJECT_NAME} POST_BUILD
    COMMAND ${CMAKE_COMMAND} -E copy_if_different
        "${CMAKE_CURRENT_SOURCE_DIR}/assets/hud_textures.txt" "$<TARGET_FILE_DIR:${PROJECT_NAME}>/hud_textures.txt")
