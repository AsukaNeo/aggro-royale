/*
 * The game's own tuning table.
 *
 * Z-Axis left their tuning table in the shipped game: 20 categories at
 * 0x1D8390, each { entries, count, name[32] }, and each entry is
 * { name[32], value, max, min, step } as floats. The code reads a value
 * through its category's pointer (mov eax, [0x1D85C0]; fld [eax+0x830]) at
 * the moment it needs it, so writing one takes effect at once, with no hook
 * in the game's code. The game's own cheats (sub_00052520, the typed codes)
 * work this way too: each writes one or two entries.
 *
 * Two entries behave differently (both in the Camera category):
 *   FOV       copied into the camera when it is set up (sub_00033FF0), so it
 *             shows from the next level or camera change
 *   Far Clip  the game writes the level's own distance over it at each level
 *             start (sub_00035910), so a tuning.ini value is lost there
 *
 * Nothing here holds the table's contents: names, defaults and ranges are
 * read from the player's own default.xbe at start. The table is in .data and
 * is not part of the game's saves, so none of this reaches them, and the
 * flags the typed cheats set in the save (0x1EA2A0) are left alone.
 */
#include <windows.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "game_options.h"       /* the toolkit's Gameplay tab */
#include "tuning.h"

extern ptrdiff_t g_xbox_mem_offset;

#define TABLE_VA    0x1D8390u
#define CATEGORIES  20
#define CAT_SIZE    40
#define ENTRY_SIZE  48
#define NAME_LEN    32
#define MAX_ENTRIES 512

typedef struct {
    uint32_t va;                /* of the entry */
    int      cat;
    int      nth;               /* 2 for the second entry of that name in its category */
    char     name[NAME_LEN + 1];
    float    def;               /* the game's own value */
    float    lo, hi, step;      /* its range, widened to hold the default */
    float    base;              /* tuning.ini's value, or def */
} Entry;

static Entry s_entry[MAX_ENTRIES];
static int   s_entries;
static char  s_cat_name[CATEGORIES][NAME_LEN + 1];
static uint32_t s_cat_va[CATEGORIES];
static char  s_dir[MAX_PATH];
static volatile LONG s_ready;   /* the game's memory holds the table */

/* ── The table, from default.xbe ───────────────────────────── */

typedef struct { const uint8_t *data; size_t size; } Xbe;

/* n bytes of the image at va, or NULL where the file does not hold them. */
static const uint8_t *xbe_at(const Xbe *x, uint32_t va, uint32_t n)
{
    uint32_t base, count, headers, i;
    if (x->size < 0x178)
        return NULL;
    memcpy(&base, x->data + 0x104, 4);
    memcpy(&count, x->data + 0x11C, 4);
    memcpy(&headers, x->data + 0x120, 4);
    headers -= base;
    for (i = 0; i < count && i < 256; i++) {
        uint32_t s[5];          /* flags, va, size, file offset, file size */
        if ((uint64_t)headers + (uint64_t)i * 56 + sizeof s > x->size)
            return NULL;
        memcpy(s, x->data + headers + i * 56, sizeof s);
        if (va >= s[1] && (uint64_t)va + n <= (uint64_t)s[1] + s[4]
            && (uint64_t)s[3] + (va - s[1]) + n <= x->size)
            return x->data + s[3] + (va - s[1]);
    }
    return NULL;
}

static void copy_name(char out[NAME_LEN + 1], const uint8_t *in)
{
    size_t n;
    memcpy(out, in, NAME_LEN);
    out[NAME_LEN] = 0;
    for (n = strlen(out); n && out[n - 1] == ' '; n--)
        out[n - 1] = 0;
}

static void table_load(const Xbe *x)
{
    int c, e, k;
    s_entries = 0;
    for (c = 0; c < CATEGORIES; c++) {
        const uint8_t *p = xbe_at(x, TABLE_VA + c * CAT_SIZE, CAT_SIZE);
        uint32_t va, count;
        if (!p)
            return;
        memcpy(&va, p, 4);
        memcpy(&count, p + 4, 4);
        copy_name(s_cat_name[c], p + 8);
        s_cat_va[c] = va;
        /* The last category is a second name for an earlier one's entries. */
        for (k = 0; k < c && s_cat_va[k] != va; k++)
            ;
        if (k < c)
            continue;
        for (e = 0; e < (int)count && s_entries < MAX_ENTRIES; e++) {
            Entry *t = &s_entry[s_entries];
            float f[4];         /* value, max, min, step */
            p = xbe_at(x, va + e * ENTRY_SIZE, ENTRY_SIZE);
            if (!p)
                break;
            memset(t, 0, sizeof *t);
            t->va = va + e * ENTRY_SIZE;
            t->cat = c;
            copy_name(t->name, p);
            memcpy(f, p + NAME_LEN, sizeof f);
            t->def = t->base = f[0];
            /* A few ship with a value outside their own range. */
            t->hi = f[1] > f[0] ? f[1] : f[0];
            t->lo = f[2] < f[0] ? f[2] : f[0];
            t->step = f[3];
            t->nth = 1;
            for (k = 0; k < s_entries; k++)
                if (s_entry[k].cat == c && !_stricmp(s_entry[k].name, t->name))
                    t->nth++;
            s_entries++;
        }
    }
}

static Entry *find_va(uint32_t va)
{
    int i;
    for (i = 0; i < s_entries; i++)
        if (s_entry[i].va == va)
            return &s_entry[i];
    return NULL;
}

static void poke(const Entry *t, float v)
{
    LONG bits;
    memcpy(&bits, &v, 4);       /* whole, as the game may be reading it */
    InterlockedExchange((volatile LONG *)((uintptr_t)t->va + NAME_LEN + g_xbox_mem_offset), bits);
}

/* The fewest digits that read back as the same float: 0.1, not 0.100000001. */
static void fmt(char *out, size_t n, float v)
{
    int digits;
    for (digits = 6; digits <= 9; digits++) {
        snprintf(out, n, "%.*g", digits, (double)v);
        if (strtof(out, NULL) == v)
            break;
    }
}

/* ── tuning.ini ────────────────────────────────────────────── */

static char *trim(char *s)
{
    char *e;
    while (*s == ' ' || *s == '\t')
        s++;
    e = s + strlen(s);
    while (e > s && strchr(" \t\r\n", e[-1]))
        *--e = 0;
    return s;
}

/* "Name", or "Name #2" for the second entry a category has of that name. */
static Entry *find_name(int cat, const char *key)
{
    char name[96], *hash;
    int i, nth = 1;
    snprintf(name, sizeof name, "%s", key);
    hash = strrchr(name, '#');
    if (hash && hash > name && hash[1] >= '2' && hash[1] <= '9' && !hash[2]) {
        nth = hash[1] - '0';
        *hash = 0;
        trim(name);
    }
    for (i = 0; i < s_entries; i++)
        if (s_cat_va[s_entry[i].cat] == s_cat_va[cat] && s_entry[i].nth == nth
            && !_stricmp(s_entry[i].name, name))
            return &s_entry[i];
    return NULL;
}

static void ini_load(void)
{
    char path[MAX_PATH + 32], line[512];
    int cat = -1, set = 0, ignored = 0, no = 0, c;
    FILE *f;

    snprintf(path, sizeof path, "%s\\tuning.ini", s_dir);
    f = fopen(path, "r");
    if (!f)
        return;
    while (fgets(line, sizeof line, f)) {
        char *s = line, *eq, *end;
        Entry *t;
        float v, kept;
        no++;
        if (no == 1 && !memcmp(s, "\xEF\xBB\xBF", 3))
            s += 3;             /* Notepad's UTF-8 mark */
        if ((end = strchr(s, ';')) != NULL)
            *end = 0;           /* a comment; '#' starts one entry's name */
        s = trim(s);
        if (!*s)
            continue;
        if (*s == '[') {
            end = strchr(s, ']');
            if (end)
                *end = 0;
            s = trim(s + 1);
            cat = -1;
            for (c = 0; c < CATEGORIES && cat < 0; c++)
                if (!_stricmp(s, s_cat_name[c]))
                    cat = c;
            if (cat < 0)
                fprintf(stderr, "[TUNING] line %d: no category \"%s\"\n", no, s);
            continue;
        }
        eq = strrchr(s, '=');
        if (cat < 0 || !eq) {
            fprintf(stderr, "[TUNING] line %d ignored: %s\n", no,
                    eq ? "not under a known [Category]" : "not \"Entry = value\"");
            ignored++;
            continue;
        }
        *eq = 0;
        s = trim(s);
        t = find_name(cat, s);
        if (!t) {
            fprintf(stderr, "[TUNING] line %d ignored: no \"%s\" in [%s]\n", no, s, s_cat_name[cat]);
            ignored++;
            continue;
        }
        eq = trim(eq + 1);
        v = strtof(eq, &end);
        if (end == eq || *end || !isfinite(v)) {
            fprintf(stderr, "[TUNING] line %d ignored: \"%s\" is not a number\n", no, eq);
            ignored++;
            continue;
        }
        kept = v < t->lo ? t->lo : v > t->hi ? t->hi : v;
        if (kept != v)
            fprintf(stderr, "[TUNING] line %d: %s goes from %g to %g; using %g\n",
                    no, t->name, t->lo, t->hi, kept);
        t->base = kept;
        set++;
    }
    fclose(f);
    fprintf(stderr, "[TUNING] %s: %d set, %d ignored\n", path, set, ignored);
}

int ar_tuning_write_reference(void)
{
    char path[MAX_PATH + 32], val[32], lo[32], hi[32], left[80];
    int i, cat = -1, ok;
    FILE *f;

    if (!s_entries)
        return 0;
    snprintf(path, sizeof path, "%s\\tuning-reference.ini", s_dir);
    f = fopen(path, "w");
    if (!f) {
        fprintf(stderr, "[TUNING] could not write %s\n", path);
        return 0;
    }
    fprintf(f,
        "; Every value in the game's tuning table, read from your default.xbe,\n"
        "; with the range each one takes.\n"
        ";\n"
        "; This file is only a list and changes nothing. To change the game, make a\n"
        "; tuning.ini beside it with the [Category] and the lines you want, without\n"
        "; the ; in front. It's read when the game starts. Delete it to go back.\n"
        ";\n"
        "; Some values do nothing: the finished game no longer reads them. Camera:\n"
        "; FOV shows from the next level, and each level sets its own Far Clip.\n");
    for (i = 0; i < s_entries; i++) {
        const Entry *t = &s_entry[i];
        if (t->cat != cat) {
            cat = t->cat;
            fprintf(f, "\n[%s]\n", s_cat_name[cat]);
        }
        fmt(val, sizeof val, t->def);
        fmt(lo, sizeof lo, t->lo);
        fmt(hi, sizeof hi, t->hi);
        if (t->nth > 1)
            snprintf(left, sizeof left, ";%s #%d = %s", t->name, t->nth, val);
        else
            snprintf(left, sizeof left, ";%s = %s", t->name, val);
        fprintf(f, "%-46s ; %s to %s\n", left, lo, hi);
    }
    ok = !ferror(f);
    ok &= fclose(f) == 0;
    fprintf(stderr, "[TUNING] %s %s (%d entries)\n", ok ? "wrote" : "could not write", path, s_entries);
    return ok;
}

/* ── The Gameplay tab ──────────────────────────────────────── */

enum { OPT_JUICE_REFILL, OPT_JUICE_DRAIN, OPT_JUICE_CRASH, OPT_PRACTICE,
       OPT_GRIND, OPT_MANUAL, OPT_HANDPLANT, OPT_SPIN, OPT_WALLRIDE,
       OPT_SHUFFLE, OPT_SONG_TITLES, OPT_DRAW, OPT_HUD, OPT_REFERENCE, OPT_COUNT };

static const char *reference_action(void)
{
    return ar_tuning_write_reference() ? "Saved to tuning-reference.ini"
                                       : "Could not write tuning-reference.ini";
}

static const char *const s_draw_names[] = { "Game's own", "Far", "Farthest" };
static const char *const s_drain_names[] = { "Normal", "Half", "None", "Refills" };

static const XboxGameOption s_options[OPT_COUNT] = {
    { "refill_juice", "Refill empty juice", "Assists",
      "An empty juice meter refills to half instead of ending a career run.", NULL, 0, NULL },
    { "juice_drain", "Juice drain", "Assists",
      "How fast the juice meter runs down on its own. Refills makes it fill back up "
      "slowly instead, as the game's own juice cheat does.", s_drain_names, 4, NULL },
    { "keep_juice", "Keep juice in a crash", "Assists",
      "Falling no longer takes juice from the meter.", NULL, 0, NULL },
    { "practice_points", "Practice points", "Assists",
      "F5, or Back and left on the d-pad, keeps the spot where you are skating. F6, or "
      "Back and right, takes you back to it, facing the same way, to try a line again.",
      NULL, 0, NULL },
    { "perfect_grind", "Perfect grind", "Cheats",
      "Your balance no longer drifts in a grind. You can still tip over by steering. "
      "Counts from your next grind.", NULL, 0, NULL },
    { "perfect_manual", "Perfect manual", "Cheats",
      "Your balance no longer drifts in a manual. You can still tip over by steering. "
      "Counts from your next manual.", NULL, 0, NULL },
    { "perfect_handplant", "Perfect handplant", "Cheats",
      "Your balance no longer drifts in a handplant. You can still tip over by steering. "
      "Counts from your next handplant.", NULL, 0, NULL },
    { "super_spin", "Super spin", "Cheats",
      "Spins twice as fast in the air.", NULL, 0, NULL },
    { "low_gravity_wallride", "Low-gravity wall ride", "Cheats",
      "Wall rides hold their height for longer.", NULL, 0, NULL },
    { "shuffle", "Shuffle", "Music",
      "Plays the songs that are on in a random order, each once before any repeats. "
      "Off plays them in the game's order.", NULL, 0, NULL },
    { "song_titles", "Song titles", "Music",
      "Shows the song and its artist in the corner for a few seconds when one starts.",
      NULL, 0, NULL, 1 },
    { "draw_distance", "Draw distance", "View",
      "How far you can see: the level's own distance, twice it, or four times, with its fog "
      "moved out to match. From the next level.", s_draw_names, 3, NULL },
    { "hide_hud", "Hide HUD", "View",
      "Hides the juice meter, the score and the trick names, for clean screenshots. "
      "F7 switches it as you play. The pause menu still shows.", NULL, 0, NULL },
    { NULL, "Write tuning list", "Tuning",
      "Saves tuning-reference.ini beside the settings: every value in the game's tuning table "
      "with its range, for making a tuning.ini.", NULL, 0, reference_action },
};

/* What each option writes while it is on. The values are the ones the game's
 * own typed cheats use, which lie outside some entries' ranges; the short
 * grind push, which those leave in, would still tip a run of quick grinds. */
typedef struct { int opt; uint32_t va; float value; int scale; } Write;
static const Write s_writes[] = {
    { OPT_JUICE_REFILL, 0x1D3890, 0.0f, 0 },     /* General: Death by Juice */
    { OPT_JUICE_CRASH, 0x1D5210, 0.0f, 0 },     /* Juice: Juice Lost/Level on crash */
    { OPT_GRIND,       0x1D72B0, 0.0f, 0 },     /* Grind Balance Factor */
    { OPT_GRIND,       0x1D7310, 0.0f, 0 },     /* Grind Balance Init */
    { OPT_GRIND,       0x1D7460, 0.0f, 0 },     /* Grind Balance Short Init */
    { OPT_MANUAL,      0x1D75B0, 0.0f, 0 },     /* Manual Balance Factor */
    { OPT_MANUAL,      0x1D7610, 0.0f, 0 },     /* Manual Balance Init */
    { OPT_HANDPLANT,   0x1D74C0, 0.0f, 0 },     /* Stall Balance Factor */
    { OPT_HANDPLANT,   0x1D7520, 0.0f, 0 },     /* Stall Balance Init */
    { OPT_SPIN,        0x1D4A00, 640.0f, 0 },   /* Physics: Air Rotate */
    { OPT_WALLRIDE,    0x1D7A30, 3.0f, 0 },     /* Wall Ride Gravity */
    { OPT_JUICE_DRAIN, 0x1D5240, 0.5f, 1 },     /* Juice: Max Juice Degradation, scaled */
};

/* Bring one option's entries to its value; off puts back tuning.ini's, or
 * the game's own. Only a change writes, so with everything off the table is
 * never touched. */
static void option_write(int opt, int value)
{
    size_t i;
    for (i = 0; i < sizeof s_writes / sizeof s_writes[0]; i++) {
        const Write *w = &s_writes[i];
        const Entry *t = w->opt == opt ? find_va(w->va) : NULL;
        float v;
        if (!t)
            continue;
        v = !value ? t->base
          : !w->scale ? w->value
          : value == 1 ? t->base * w->value
          : value == 3 ? -0.2f          /* the game's typed juice cheat's value */
          : 0.0f;
        poke(t, v);
        fprintf(stderr, "[TUNING] %s = %g\n", t->name, v);
    }
}

static void option_changed(int opt, int value)
{
    if (s_ready)                /* before that, ar_tuning_apply picks it up */
        option_write(opt, value);
}

/* ── Start-up ──────────────────────────────────────────────── */

void ar_tuning_init(const void *xbe, size_t xbe_size, const char *dir)
{
    Xbe x;
    x.data = (const uint8_t *)xbe;
    x.size = xbe_size;
    snprintf(s_dir, sizeof s_dir, "%s", dir);
    table_load(&x);
    if (!s_entries)
        fprintf(stderr, "[TUNING] no tuning table in this default.xbe\n");
    /* Registered either way: the music rows work without the table. */
    xbox_FramebufferSetGameOptions(s_options, OPT_COUNT, option_changed);
}

int ar_hud_hidden(void)
{
    return xbox_FramebufferGameOption(OPT_HUD);
}

void ar_hud_set_hidden(int on)
{
    xbox_FramebufferSetGameOption(OPT_HUD, on ? 1 : 0);
}

int ar_practice_on(void)
{
    return xbox_FramebufferGameOption(OPT_PRACTICE);
}

int ar_music_shuffle(void)
{
    return xbox_FramebufferGameOption(OPT_SHUFFLE);
}

float ar_view_distance_scale(void)
{
    int v = xbox_FramebufferGameOption(OPT_DRAW);
    return v == 2 ? 4.0f : v == 1 ? 2.0f : 1.0f;
}

int ar_music_titles(void)
{
    return xbox_FramebufferGameOption(OPT_SONG_TITLES);
}

void ar_tuning_apply(void)
{
    int i, v;
    if (!s_entries)
        return;
    ini_load();
    for (i = 0; i < s_entries; i++)
        if (s_entry[i].base != s_entry[i].def)
            poke(&s_entry[i], s_entry[i].base);
    InterlockedExchange(&s_ready, 1);   /* a change made from here on writes itself */
    for (i = 0; i < OPT_COUNT; i++)
        if ((v = xbox_FramebufferGameOption(i)) != 0)
            option_write(i, v);
}
