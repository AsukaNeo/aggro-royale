/* Practice points (Gameplay > Assists): F5, or Back and left on the d-pad,
 * keeps the spot where the skater is; F6, or Back and right, puts them back
 * there, standing still and facing the same way, to try a line again.
 *
 * The skater is [[0x1E9FAC]+0x10]+0x20. What a spot needs, from watching it
 * as you skate: the position at +0x50 (its fourth float grows with speed),
 * the facing as a quaternion at +0x60, and the block at +0xA0: position,
 * velocity (+0xB0) and a matrix (+0xC0..+0xFF, rows, then the position
 * again), with last frame's copy of it at +0x100. The speed is kept at
 * +0x1F4..+0x1FF too; going back zeroes it and both velocities, so the
 * skater stands still. The state byte at +0x84 is 0 rolling and 1 standing,
 * the only states a spot is kept in; going back sets 0, and the game stands
 * the skater up. +0x90 bit 2 is set while falling.
 *
 * Going back waits while the skater is on a rail, in a manual, a handplant
 * or a wall ride (states 5, 7, 8, 12, 14): those keep their own hold on the
 * skater, and a grind moved away carries on along nothing. It happens as
 * soon as the trick ends.
 *
 * It runs on the game's thread, before each frame, so the game never sees
 * half a move. Only in a level (0x21B920, the music playlist, exists from a
 * level's start to its end) and never in the tutorial (level 7). */
#include <windows.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

#include "gen/recomp_types.h"
#include "game_options.h"
#include "input/xinput_xbox.h"
#include "input/keyboard.h"
#include "tuning.h"
#include "practice.h"

#define SK_OFF      0x20
#define ST_GROUND   0                 /* rolling */
#define ST_STAND    1                 /* standing still */

static uint8_t  s_pos[16], s_quat[16], s_mat[64];
static uint32_t s_level = 0xFFFFFFFFu;  /* the level the spot is in */
static int      s_have;
static int      s_pending;              /* going back, once the trick ends */
static unsigned s_prev;                 /* last frame's pad combinations */

enum { K_SAVE = 1, K_LOAD = 2 };

static uint32_t skater(void)
{
    uint32_t g = MEM32(0x1E9FACu), p;
    if (!g)
        return 0;
    p = MEM32(g + 0x10);
    return p ? p + SK_OFF : 0;
}

/* The pad's combinations held this frame (Back and a d-pad side). */
static unsigned pad_buttons(void)
{
    unsigned b = 0;
    XBOX_INPUT_STATE st;
    memset(&st, 0, sizeof st);
    if (xbox_InputGetStateRaw(0, &st) == ERROR_SUCCESS) {
        WORD w = st.Gamepad.wButtons;
        if (w & XBOX_GAMEPAD_BACK) {
            if (w & XBOX_GAMEPAD_DPAD_LEFT)  b |= K_SAVE;
            if (w & XBOX_GAMEPAD_DPAD_RIGHT) b |= K_LOAD;
        }
    }
    return b;
}

static int busy(uint32_t sk)
{
    switch (MEM8(sk + 0x84)) {
    case 5: case 7:                     /* grinding */
    case 8:                             /* handplant */
    case 12:                            /* wall ride */
    case 14:                            /* manual */
        return 1;
    }
    return 0;
}

static void go_back(uint32_t sk)
{
    int k;
    for (k = 0; k < 2; k++) {           /* this frame's block, then last frame's */
        uint32_t blk = sk + 0xA0 + k * 0x60;
        memcpy((void *)XBOX_PTR(blk), s_pos, sizeof s_pos);
        MEMF(blk + 0x0C) = 0.0f;
        memset((void *)XBOX_PTR(blk + 0x10), 0, 12);         /* velocity */
        memcpy((void *)XBOX_PTR(blk + 0x20), s_mat, sizeof s_mat);
    }
    memcpy((void *)XBOX_PTR(sk + 0x50), s_pos, sizeof s_pos);
    MEMF(sk + 0x5C) = 0.0f;
    memcpy((void *)XBOX_PTR(sk + 0x60), s_quat, sizeof s_quat);
    memset((void *)XBOX_PTR(sk + 0x1F4), 0, 12);             /* speed */
    MEM8(sk + 0x84) = ST_GROUND;
    MEM32(sk + 0x90) &= ~4u;
    s_pending = 0;
    fprintf(stderr, "[PRACTICE] back to %.1f %.1f %.1f\n",
            MEMF(sk + 0x50), MEMF(sk + 0x54), MEMF(sk + 0x58));
}

static void note(const char *title, const char *line2)
{
    xbox_FramebufferShowCard("PRACTICE POINT", title, line2, 2000);
}

void ar_practice_frame(void)
{
    unsigned b, pressed;
    uint32_t sk, level;

    if (!ar_practice_on()) {
        s_prev = 0;
        xbox_FramebufferKeyPresses(VK_F5);  /* no stale press when switched on */
        xbox_FramebufferKeyPresses(VK_F6);
        return;
    }
    b = pad_buttons();
    pressed = b & ~s_prev;
    s_prev = b;
    /* The keys: presses since the last frame, from the window's own keys. */
    if (xbox_FramebufferKeyPresses(VK_F5)) pressed |= K_SAVE;
    if (xbox_FramebufferKeyPresses(VK_F6)) pressed |= K_LOAD;
    if (!pressed && !s_pending)
        return;
    level = MEM32(0x1E9FA4u);
    sk = skater();
    if (!sk || !MEM32(0x21B920u) || level == 7) {   /* not skating a level */
        s_pending = 0;
        return;
    }
    if (level != s_level)
        s_have = s_pending = 0;         /* a spot from another level */

    if (pressed & K_SAVE) {
        if ((MEM8(sk + 0x84) != ST_GROUND && MEM8(sk + 0x84) != ST_STAND) || (MEM32(sk + 0x90) & 4)) {
            note("Not kept", "Keep a spot on the ground.");
            return;
        }
        memcpy(s_pos, (void *)XBOX_PTR(sk + 0x50), sizeof s_pos);
        memcpy(s_quat, (void *)XBOX_PTR(sk + 0x60), sizeof s_quat);
        memcpy(s_mat, (void *)XBOX_PTR(sk + 0xC0), sizeof s_mat);
        s_level = level;
        s_have = 1;
        note("Kept", "F6, or Back and right, comes back here.");
        fprintf(stderr, "[PRACTICE] kept %.1f %.1f %.1f in level %u\n",
                MEMF(sk + 0x50), MEMF(sk + 0x54), MEMF(sk + 0x58), (unsigned)level);
    } else if (pressed & K_LOAD) {
        if (!s_have) {
            note("No spot kept", "F5, or Back and left, keeps one.");
            return;
        }
        s_pending = 1;
    }
    if (s_pending && !busy(sk))
        go_back(sk);
}
