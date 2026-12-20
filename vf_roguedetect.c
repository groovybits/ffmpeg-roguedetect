/*
 * Native temporal pHash detector for one- and two-frame interruptions.
 * Detection rules derived from groovybits/ndi_phash_cleaner.
 * No image hash library is required.
 */

#include <inttypes.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

#include "libavutil/common.h"
#include "libavutil/dict.h"
#include "libavutil/intreadwrite.h"
#include "libavutil/mathematics.h"
#include "libavutil/opt.h"
#include "libavutil/pixdesc.h"
#include "libavutil/timestamp.h"
#include "avfilter.h"
#include "filters.h"
#include "video.h"

#define SIDE 32
#define BANDS 8
#define TAG "lavfi.roguedetect."

typedef struct Span {
    int first, last;
    float left, middle, right;
} Span;

typedef struct Picture {
    AVFrame *frame;
    uint64_t hash;
    int64_t number;
} Picture;

typedef struct RogueContext {
    const AVClass *class;
    int threshold, match, maxframes, pair, hash_output, log_events;
    Span cols[SIDE], rows[SIDE];
    double basis[BANDS][SIDE];
    int rgb, step, offset[3], shift, wide;
    Picture queue[3];
    int count, have_prev, status;
    int64_t next, status_pts;
    uint64_t prev;
} RogueContext;

#define OFFSET(x) offsetof(RogueContext, x)
#define FLAGS (AV_OPT_FLAG_VIDEO_PARAM | AV_OPT_FLAG_FILTERING_PARAM)
static const AVOption roguedetect_options[] = {
    { "threshold", "minimum change in bits, exclusive", OFFSET(threshold), AV_OPT_TYPE_INT,  { .i64 = 16 }, 0, 64, FLAGS },
    { "match", "maximum distance between surrounding hashes", OFFSET(match), AV_OPT_TYPE_INT, { .i64 = 8 }, 0, 64, FLAGS },
    { "maxframes", "longest interruption to detect", OFFSET(maxframes), AV_OPT_TYPE_INT, { .i64 = 2 }, 1, 2, FLAGS },
    { "pair", "maximum distance inside a two-frame interruption", OFFSET(pair), AV_OPT_TYPE_INT, { .i64 = 0 }, 0, 64, FLAGS },
    { "hash", "attach each 64-bit pHash as hexadecimal metadata", OFFSET(hash_output), AV_OPT_TYPE_BOOL, { .i64 = 0 }, 0, 1, FLAGS },
    { "log", "log one line per candidate", OFFSET(log_events), AV_OPT_TYPE_BOOL, { .i64 = 1 }, 0, 1, FLAGS },
    { NULL }
};
AVFILTER_DEFINE_CLASS(roguedetect);

static const enum AVPixelFormat pix_fmts[] = {
    AV_PIX_FMT_GRAY8, AV_PIX_FMT_GRAY10, AV_PIX_FMT_GRAY12, AV_PIX_FMT_GRAY16,
    AV_PIX_FMT_YUV420P, AV_PIX_FMT_YUV422P, AV_PIX_FMT_YUV444P,
    AV_PIX_FMT_YUV410P, AV_PIX_FMT_YUV411P, AV_PIX_FMT_YUV440P,
    AV_PIX_FMT_YUVJ420P, AV_PIX_FMT_YUVJ422P, AV_PIX_FMT_YUVJ444P, AV_PIX_FMT_YUVJ440P,
    AV_PIX_FMT_YUVA420P, AV_PIX_FMT_YUVA422P, AV_PIX_FMT_YUVA444P,
    AV_PIX_FMT_YUV420P9, AV_PIX_FMT_YUV422P9, AV_PIX_FMT_YUV444P9,
    AV_PIX_FMT_YUV420P10, AV_PIX_FMT_YUV422P10, AV_PIX_FMT_YUV444P10,
    AV_PIX_FMT_YUV420P12, AV_PIX_FMT_YUV422P12, AV_PIX_FMT_YUV444P12,
    AV_PIX_FMT_YUV420P14, AV_PIX_FMT_YUV422P14, AV_PIX_FMT_YUV444P14,
    AV_PIX_FMT_YUV420P16, AV_PIX_FMT_YUV422P16, AV_PIX_FMT_YUV444P16,
    AV_PIX_FMT_NV12, AV_PIX_FMT_NV21, AV_PIX_FMT_NV16,
    AV_PIX_FMT_P010, AV_PIX_FMT_P016, AV_PIX_FMT_P210, AV_PIX_FMT_P216,
    AV_PIX_FMT_YUYV422, AV_PIX_FMT_UYVY422,
    AV_PIX_FMT_RGB24, AV_PIX_FMT_BGR24, AV_PIX_FMT_BGRA, AV_PIX_FMT_RGBA,
    AV_PIX_FMT_ARGB, AV_PIX_FMT_ABGR, AV_PIX_FMT_RGB0, AV_PIX_FMT_BGR0,
    AV_PIX_FMT_0RGB, AV_PIX_FMT_0BGR,
    AV_PIX_FMT_NONE
};

/* Pixel coverage in units of 1/32 pixel. Edges can straddle two cells. */
static void make_spans(Span dst[SIDE], int extent)
{
    for (int i = 0; i < SIDE; i++) {
        const int64_t a = (int64_t)i * extent, b = a + extent;
        Span *s = &dst[i];

        s->first = a / SIDE;
        s->last  = (b - 1) / SIDE;
        s->left  = s->first == s->last ? 1.f : (float)(SIDE - a % SIDE) / extent;
        s->right = (float)(1 + (b - 1) % SIDE) / extent;
        s->middle = (float)SIDE / extent;
    }
}

static int config_input(AVFilterLink *inlink)
{
    RogueContext *s = inlink->dst->priv;
    const AVPixFmtDescriptor *desc = av_pix_fmt_desc_get(inlink->format);

    s->rgb = !!(desc->flags & AV_PIX_FMT_FLAG_RGB);
    s->step = desc->comp[0].step;
    s->wide = desc->comp[0].depth > 8;
    s->shift = desc->comp[0].depth - 8 + desc->comp[0].shift;
    for (int i = 0; i < (s->rgb ? 3 : 1); i++)
        s->offset[i] = desc->comp[i].offset;
    make_spans(s->cols, inlink->w);
    make_spans(s->rows, inlink->h);
    for (int k = 0; k < BANDS; k++) {
        const double norm = sqrt((k ? 2.0 : 1.0) / SIDE);
        for (int i = 0; i < SIDE; i++)
            s->basis[k][i] = norm * cos(M_PI * (i + 0.5) * k / SIDE);
    }
    return 0;
}

static av_always_inline unsigned sample_y(const RogueContext *s,
                                        const uint8_t *row, int x)
{
    const uint8_t *p = row + (ptrdiff_t)x * s->step;

    if (s->rgb)
        return (9798U * p[s->offset[0]] + 19235U * p[s->offset[1]] +
                3735U * p[s->offset[2]] + 16384U) >> 15;
    if (s->wide)
        return AV_RN16(p) >> s->shift;
    return p[s->offset[0]];
}

static av_always_inline float span_weight(const Span *s, int pos)
{
    return pos == s->first ? s->left : pos == s->last ? s->right : s->middle;
}

/* Integer shrink factors use one sum and one rounding step per cell.
 * The 2x2 fast path rounds half up, matching the original NDI thumbnail. */
static void whole_cells(const RogueContext *s, const AVFrame *pic,
                        uint8_t dst[SIDE][SIDE])
{
    const int dx = pic->width / SIDE, dy = pic->height / SIDE;
    const float scale = 1.f / ((int64_t)dx * dy);

    for (int y = 0; y < SIDE; y++) {
        uint64_t sums[SIDE] = { 0 };

        for (int j = y * dy; j < (y + 1) * dy; j++) {
            const uint8_t *line = pic->data[0] + (ptrdiff_t)j * pic->linesize[0];
            for (int x = 0; x < SIDE; x++) {
                uint64_t sum = 0;
                if (s->step == 1) {
                    for (int i = x * dx; i < (x + 1) * dx; i++)
                        sum += line[i];
                } else {
                    for (int i = x * dx; i < (x + 1) * dx; i++)
                        sum += sample_y(s, line, i);
                }
                sums[x] += sum;
            }
        }
        for (int x = 0; x < SIDE; x++)
            dst[y][x] = dx == 2 && dy == 2 ? (sums[x] + 2) >> 2
                                           : av_clip_uint8(lrintf(sums[x] * scale));
    }
}

/* Separable area resampling. No copy of the full-size picture is needed. */
static void thumbnail(const RogueContext *s, const AVFrame *pic,
                      uint8_t dst[SIDE][SIDE])
{
#ifdef __clang__
#pragma clang fp contract(off)
#endif
    if (!(pic->width % SIDE) && !(pic->height % SIDE)) {
        whole_cells(s, pic, dst);
        return;
    }
    for (int y = 0; y < SIDE; y++) {
        const Span *v = &s->rows[y];
        float sum[SIDE] = { 0 };

        for (int j = v->first; j <= v->last; j++) {
            const uint8_t *row = pic->data[0] + (ptrdiff_t)j * pic->linesize[0];
            const float weight = span_weight(v, j);

            for (int x = 0; x < SIDE; x++) {
                const Span *h = &s->cols[x];
                float acc = 0.f;

                if (s->step == 1) {
                    for (int i = h->first; i <= h->last; i++)
                        acc += span_weight(h, i) * row[i];
                } else {
                    for (int i = h->first; i <= h->last; i++)
                        acc += span_weight(h, i) * sample_y(s, row, i);
                }
                sum[x] += weight * acc;
            }
        }
        for (int x = 0; x < SIDE; x++)
            dst[y][x] = av_clip_uint8(lrintf(sum[x]));
    }
}

/* Orthonormal DCT-II, restricted to the low 8x8 band. Removing a
 * constant from AC inputs keeps a perfectly flat picture exactly flat. */
static uint64_t fingerprint(const RogueContext *s, const AVFrame *pic)
{
    uint8_t block[SIDE][SIDE];
    double tmp[SIDE][BANDS], mean = 0.;
    float dct[BANDS][BANDS];
    uint64_t hash = 0;

    thumbnail(s, pic, block);
    for (int y = 0; y < SIDE; y++) {
        for (int u = 0; u < BANDS; u++) {
            const double base = u ? block[y][0] : 0.;
            double val = 0.;
            for (int x = 0; x < SIDE; x++)
                val += (block[y][x] - base) * s->basis[u][x];
            tmp[y][u] = val;
        }
    }
    for (int v = 0; v < BANDS; v++) {
        for (int u = 0; u < BANDS; u++) {
            const double base = v ? tmp[0][u] : 0.;
            double val = 0.;
            for (int y = 0; y < SIDE; y++)
                val += (tmp[y][u] - base) * s->basis[v][y];
            dct[v][u] = (u || v) ? (float)val : 0.f;
            mean += dct[v][u];
        }
    }
    mean /= BANDS * BANDS;
    for (int v = 0; v < BANDS; v++) {
        unsigned byte = 0;
        for (int u = 0; u < BANDS; u++)
            byte |= (dct[v][u] > (float)mean) << u;
        hash = (hash << 8) | byte;
    }
    return hash;
}

static int annotate(AVFilterContext *ctx)
{
    RogueContext *s = ctx->priv;
    Picture *q = s->queue;
    int enter, middle, leave, back, len, ret;

    if (!s->have_prev || s->count < 2)
        return 0;
    enter = av_popcount64(s->prev ^ q[0].hash);
    if (enter <= s->threshold)
        return 0;
    middle = av_popcount64(q[0].hash ^ q[1].hash);
    back = av_popcount64(s->prev ^ q[1].hash);
    if (middle > s->threshold && back <= s->match) {
        len = 1;
        leave = middle;
    } else if (s->maxframes == 2 && s->count >= 3 && middle <= s->pair) {
        len = 2;
        back = av_popcount64(s->prev ^ q[2].hash);
        leave = av_popcount64(q[1].hash ^ q[2].hash);
        /* The original identical-pair rule checks entry and return only.
         * For the optional approximate pair, also require a strong exit. */
        if (back > s->match || (middle && leave <= s->threshold))
            return 0;
    } else {
        return 0;
    }

    if ((ret = av_dict_set_int(&q->frame->metadata, TAG "start", q->number, 0)) < 0 ||
        (ret = av_dict_set_int(&q->frame->metadata, TAG "length", len, 0)) < 0 ||
        (ret = av_dict_set_int(&q->frame->metadata, TAG "in", enter, 0)) < 0 ||
        (ret = av_dict_set_int(&q->frame->metadata, TAG "out", leave, 0)) < 0 ||
        (ret = av_dict_set_int(&q->frame->metadata, TAG "return", back, 0)) < 0)
        return ret;
    if (s->log_events)
        av_log(ctx, AV_LOG_INFO, "start=%"PRId64" pts=%s time=%s length=%d in=%d out=%d return=%d\n",
               q->number, av_ts2str(q->frame->pts),
               av_ts2timestr(q->frame->pts, &ctx->inputs[0]->time_base),
               len, enter, leave, back);
    return 0;
}

static int activate(AVFilterContext *ctx)
{
    RogueContext *s = ctx->priv;
    AVFilterLink *in = ctx->inputs[0], *out = ctx->outputs[0];
    int ret;

    FF_FILTER_FORWARD_STATUS_BACK(out, in);
    while (!s->status && s->count <= s->maxframes) {
        AVFrame *frame;
        Picture *p;

        ret = ff_inlink_consume_frame(in, &frame);
        if (ret < 0)
            return ret;
        if (!ret) {
            if (ff_inlink_acknowledge_status(in, &s->status, &s->status_pts))
                break;
            FF_FILTER_FORWARD_WANTED(out, in);
            return FFERROR_NOT_READY;
        }
        if (frame->width != in->w || frame->height != in->h ||
            frame->format != in->format) {
            av_log(ctx, AV_LOG_ERROR, "Reinitialize the graph for a format or size change.\n");
            av_frame_free(&frame);
            return AVERROR(EINVAL);
        }
        p = &s->queue[s->count++];
        p->frame = frame;
        p->number = s->next++;
        p->hash = fingerprint(s, frame);
        if (s->hash_output) {
            char hex[17];
            snprintf(hex, sizeof(hex), "%016"PRIx64, p->hash);
            ret = av_dict_set(&frame->metadata, TAG "hash", hex, 0);
            if (ret < 0)
                return ret;
        }
    }
    if (s->count) {
        AVFrame *frame = s->queue[0].frame;

        ret = annotate(ctx);
        if (ret < 0)
            return ret;
        s->have_prev = 1;
        s->prev = s->queue[0].hash;
        s->count--;
        memmove(s->queue, s->queue + 1, s->count * sizeof(*s->queue));
        return ff_filter_frame(out, frame);
    }
    if (s->status) {
        ff_outlink_set_status(out, s->status, s->status_pts);
        return 0;
    }
    return FFERROR_NOT_READY;
}

static av_cold void uninit(AVFilterContext *ctx)
{
    RogueContext *s = ctx->priv;
    for (int i = 0; i < s->count; i++)
        av_frame_free(&s->queue[i].frame);
}

static const AVFilterPad roguedetect_inputs[] = {
    {
        .name         = "default",
        .type         = AVMEDIA_TYPE_VIDEO,
        .config_props = config_input,
    },
};

const FFFilter ff_vf_roguedetect = {
    .p.name        = "roguedetect",
    .p.description = NULL_IF_CONFIG_SMALL("Detect one- or two-frame picture interruptions using perceptual hashes."),
    .p.priv_class  = &roguedetect_class,
    .p.flags       = AVFILTER_FLAG_METADATA_ONLY,
    .priv_size     = sizeof(RogueContext),
    .uninit        = uninit,
    FILTER_INPUTS(roguedetect_inputs),
    FILTER_OUTPUTS(ff_video_default_filterpad),
    FILTER_PIXFMTS_ARRAY(pix_fmts),
    .activate      = activate,
};
