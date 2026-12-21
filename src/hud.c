/* Hide HUD (Gameplay > View, or F7): the skating HUD (juice meter, score,
 * trick names and the rest) goes, for clean screenshots; the pause menus
 * stay.
 *
 * The game's UI is a tree of script objects, driven by command strings run
 * through sub_000A6280 (eax = the UI context at [0x21A3DC], ecx = the
 * command, one stack argument, 0). The in-game HUD is InGameUI.Overlay, and
 * the trick text and pop-ups are InGameUI.OverlayToggle; the game shows and
 * hides both itself with these commands, whose strings are in the exe:
 *   0x1A1198 "SET InGameUI.Overlay.Visible {0}"
 *   0x1A115C "SET InGameUI.Overlay.Visible {1}"
 *   0x1A0418 "set InGameUI.OverlayToggle.visible {0}"
 *   0x1A1134 "SET InGameUI.OverlayToggle.Visible {1}"
 * The game shows them again on its own now and then (back from the pause
 * menu, a challenge starting), so while hidden the hide is sent again every
 * few frames. Single player only: two players' HUD is MultiplayerUI. */
#include <windows.h>
#include <stdint.h>
#include <stdio.h>

#include "gen/recomp_types.h"
#include "gen/recomp_funcs.h"
#include "game_options.h"
#include "input/keyboard.h"
#include "tuning.h"
#include "hud.h"

#define REPEAT_FRAMES 10

static int s_hidden;                    /* what we last told the game */
static int s_count;

/* Run one of the game's UI commands, as its own code does. */
static void ui_command(uint32_t cmd)
{
    uint32_t a = g_eax, c = g_ecx, d = g_edx, sp = g_esp;
    g_esp -= 4; MEM32(g_esp) = 0;       /* the argument */
    g_esp -= 4; MEM32(g_esp) = 0x0004DBE8u; /* a return address of one such call */
    g_eax = MEM32(0x21A3DCu);
    g_ecx = cmd;
    sub_000A6280();
    g_esp = sp;
    g_eax = a; g_ecx = c; g_edx = d;
}

static void tell(int hide)
{
    ui_command(hide ? 0x1A1198u : 0x1A115Cu);
    ui_command(hide ? 0x1A0418u : 0x1A1134u);
}

void ar_hud_frame(void)
{
    int want, playing;

    if (xbox_FramebufferKeyPresses(VK_F7))
        ar_hud_set_hidden(!ar_hud_hidden());
    want = ar_hud_hidden();
    playing = MEM32(0x21A3DCu) && MEM32(0x21B920u)  /* in a level */
              && MEM8(0x1E9FA3u) != 4;              /* not two players */
    if (!playing) {
        s_hidden = 0;                   /* a new level shows its HUD */
        return;
    }
    if (want != s_hidden) {
        tell(want);
        s_hidden = want;
        s_count = 0;
        fprintf(stderr, "[HUD] %s\n", want ? "hidden" : "shown");
    } else if (want && ++s_count >= REPEAT_FRAMES) {
        ui_command(0x1A1198u);
        ui_command(0x1A0418u);
        s_count = 0;
    }
}
