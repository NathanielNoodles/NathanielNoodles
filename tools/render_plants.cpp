// Renders DeskPlant's real drawing and physics code to raw RGBA frames for the GitHub profile.
// Usage: render_plants out.raw row | pot DROOP | water
#include "src/draw.h"
#include "src/water.h"
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
using namespace Gdiplus;

const int FPS = 12;
const float PI2 = 6.2831853f;

struct Pot { Settings s; Plant p; float x; };   // x = plant base in scene pixels
typedef std::vector<float> Bends;

static Settings Look(int species, int scale, unsigned seed, int flowers) {
    Settings s = {};
    s.style = STYLE_REAL; s.species = species; s.holder = HOLD_TASKBAR; s.ground = GROUND_NONE;
    s.tool = TOOL_METAL_CAN; s.light = LIGHT_LEFT; s.wind = WIND_LIGHT; s.flowerCount = flowers;
    s.scalePct = scale; s.groundWidth = 200; s.seed = seed; s.glare = true;
    DefaultColors(species, s);
    return s;
}
static void EachStem(Plant& p, void (*fn)(Stem&, void*), void* ctx) {
    for (Stem& st : p.stems) fn(st, ctx);
    for (Stem& st : p.ground) fn(st, ctx);
}
static void Save(Stem& st, void* c) { ((Bends*)c)->push_back(st.bend); }
struct Mix { Bends* start; size_t i; float k; };
static void Blend(Stem& st, void* c) {
    Mix* m = (Mix*)c;
    st.bend += ((*m->start)[m->i++] - st.bend) * m->k;
    st.vel *= 1 - m->k;
}
// Ease the last second back to the first frame's pose so the loop has no jump.
static void CloseLoop(Plant& p, const Settings& s, Bends& start, int f, int frames, float time) {
    float k = (f - (frames - FPS)) / (float)FPS;
    if (k <= 0) return;
    Mix m = { &start, 0, k * k };
    EachStem(p, Blend, &m);
    UpdatePlant(p, s, 0, time, 0, 0, false);   // dt 0: only recompute the stem points
}
static void WriteFrame(FILE* out, Bitmap& bmp) {
    BitmapData bd;
    Rect r(0, 0, bmp.GetWidth(), bmp.GetHeight());
    bmp.LockBits(&r, ImageLockModeRead, PixelFormat32bppARGB, &bd);
    for (UINT y = 0; y < bd.Height; y++) fwrite((BYTE*)bd.Scan0 + y * bd.Stride, 4, bd.Width, out);
    bmp.UnlockBits(&bd);
}
static void Cursor(Graphics& g, float x, float y) {
    PointF a[7] = { {0,0},{0,17},{4,13.4f},{7,20},{10,18.7f},{7,12.2f},{12.3f,12.2f} };
    for (PointF& q : a) { q.X = x + q.X * 1.25f; q.Y = y + q.Y * 1.25f; }
    SolidBrush w(Color(255, 255, 255, 255)); Pen b(Color(255, 20, 20, 20), 1.6f);
    b.SetLineJoin(LineJoinRound);
    g.FillPolygon(&w, a, 7); g.DrawPolygon(&b, a, 7);
}

static void Row(FILE* out, int frames) {
    const int W = 880, H = 250, K = 78;
    const float k = K / 100.0f;
    std::vector<Pot> pots;
    int kinds[8] = { SP_LAVENDER, SP_TULIP, SP_FERN, SP_SUNFLOWER, SP_DAISY, SP_CACTUS, SP_ROSE, SP_SUCCULENT };
    for (int i = 0; i < 8; i++) {
        Pot q; q.s = Look(kinds[i], K, 11 + i * 5, kinds[i] == SP_SUNFLOWER ? 2 : 4); q.x = 62 + i * 108.0f;
        BuildPlant(q.p, q.s); pots.push_back(q);
    }
    const size_t plants = pots.size();
    for (int i = 0; i < 2; i++) {   // DeskPlant caps a lawn at 600 units, so use two side by side
        Pot lawn; lawn.s = Look(SP_DAISY, K, 3 + i, 1); lawn.s.ground = GROUND_WILD; lawn.s.groundWidth = 564;
        BuildPlant(lawn.p, lawn.s); lawn.p.stems.clear(); lawn.x = W * (0.25f + 0.5f * i);
        pots.push_back(lawn);
    }

    std::vector<Bends> start(pots.size());
    const int warm = 60;
    WaterFx none = {};
    for (int f = -warm; f < frames; f++) {
        float time = (f + warm) / (float)FPS, sec = f / (float)FPS;
        // The cursor wanders across, dips into the plants, and leaves on the right.
        float u = (sec - 0.6f) / 5.2f;
        bool on = u > 0 && u < 1;
        float mx = -30 + u * (W + 60), my = H - 95 + 26 * sinf(u * PI2 * 1.6f);
        Bitmap scene(W, H, PixelFormat32bppPARGB);
        Graphics g(&scene);
        g.SetInterpolationMode(InterpolationModeNearestNeighbor); g.SetPixelOffsetMode(PixelOffsetModeHalf);
        for (size_t i = 0; i < pots.size(); i++) {
            Pot& q = pots[i];
            Canvas c = GetCanvas(q.s);
            float baseY = H - 14 * k;   // every plant stands in the grass
            if (i >= plants) baseY = H - (c.h - c.baseY) * k;
            for (int step = 0; step < 5; step++)   // small physics steps, like the app at 60 fps
                UpdatePlant(q.p, q.s, 1.0f / FPS / 5, time + step / (5.0f * FPS), (mx - q.x) / k, (my - baseY) / k, on);
            if (f == 0) EachStem(q.p, Save, &start[i]);
            if (f > 0) CloseLoop(q.p, q.s, start[i], f, frames, time);
            if (f < 0) continue;
            Bitmap one((int)(c.w * k), (int)(c.h * k), PixelFormat32bppPARGB);
            RenderPlantWindow(one, q.s, q.p, none, time);
            g.DrawImage(&one, (INT)floorf(q.x - c.baseX * k), (INT)floorf(baseY - c.baseY * k));
        }
        if (f < 0) continue;
        g.SetSmoothingMode(SmoothingModeAntiAlias);
        if (on) Cursor(g, mx, my);
        WriteFrame(out, scene);
    }
    printf("%d %d\n", W, H);
}

static void OnePot(FILE* out, int frames, float droop, bool water) {
    Settings s = Look(SP_TULIP, 90, 23, 5);
    s.holder = HOLD_TERRACOTTA;
    Plant p; BuildPlant(p, s);
    Canvas c = GetCanvas(s);
    int w = c.w * 9 / 10, h = c.h * 9 / 10;
    WaterFx fx = {};
    Bends start;
    const int warm = 60;
    for (int f = -warm; f < frames; f++) {
        float time = (f + warm) / (float)FPS;
        p.droop = droop;
        if (water && f == 8) { RECT r = { 1000, 500, 1000 + w, 500 + h }; StartWatering(fx, s, r, 0, 1920); }
        for (int step = 0; step < 5; step++) {
            if (WaterActive(fx) && UpdateWater(fx, s, 1.0f / FPS / 5, -c.baseY)) p.perk = 1;
            UpdatePlant(p, s, 1.0f / FPS / 5, time + step / (5.0f * FPS), 0, 0, false);
        }
        if (f == 0) EachStem(p, Save, &start);
        if (f > 0) CloseLoop(p, s, start, f, frames, time);
        if (f < 0) continue;
        Bitmap one(w, h, PixelFormat32bppPARGB);
        RenderPlantWindow(one, s, p, fx, time);
        WriteFrame(out, one);
    }
    printf("%d %d\n", w, h);
}

int main(int argc, char** argv) {
    if (argc < 3) return 1;
    GdiplusStartupInput in; ULONG_PTR token;
    GdiplusStartup(&token, &in, nullptr);
    FILE* out = fopen(argv[1], "wb");
    if (!strcmp(argv[2], "row")) Row(out, 8 * FPS);
    else if (!strcmp(argv[2], "water")) OnePot(out, 7 * FPS, 0, true);
    else OnePot(out, 4 * FPS, (float)atof(argc > 3 ? argv[3] : "0"), false);
    fclose(out);
    GdiplusShutdown(token);
    return 0;
}
