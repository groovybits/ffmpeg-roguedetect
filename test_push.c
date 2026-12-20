/*
 * Copyright (c) 2026 Christi Kennedy
 * SPDX-License-Identifier: LGPL-2.1-or-later
 *
 * Regression test for push-mode draining in libavfilter. A regular
 * buffersink request can hide a missing activation at end of stream.
 */

#include <stdio.h>
#include <string.h>

#include "libavutil/error.h"
#include "libavutil/frame.h"
#include "libavfilter/avfilter.h"
#include "libavfilter/buffersink.h"
#include "libavfilter/buffersrc.h"

static int check_push(int frames, int maxframes, int push)
{
    const AVFilter *rd = avfilter_get_by_name("roguedetect");
    AVFilterGraph *graph = avfilter_graph_alloc();
    AVFrame *f = av_frame_alloc();
    AVFilterContext *src, *detect, *sink;
    int ret = AVERROR(ENOMEM);

    if (!graph || !f)
        goto end;
    if (!rd) {
        ret = AVERROR_FILTER_NOT_FOUND;
        goto end;
    }
    ret = avfilter_graph_create_filter(&src, avfilter_get_by_name("buffer"),
                                       "src", "video_size=64x64:pix_fmt=gray:time_base=1/30",
                                       NULL, graph);
    if (ret < 0)
        goto end;
    ret = avfilter_graph_create_filter(&detect, rd, "detect",
                                       maxframes == 1 ? "maxframes=1" : "maxframes=2",
                                       NULL, graph);
    if (ret < 0)
        goto end;
    ret = avfilter_graph_create_filter(&sink, avfilter_get_by_name("buffersink"),
                                       "sink", NULL, NULL, graph);
    if (ret < 0)
        goto end;
    if ((ret = avfilter_link(src, 0, detect, 0)) < 0 ||
        (ret = avfilter_link(detect, 0, sink, 0)) < 0 ||
        (ret = avfilter_graph_config(graph, NULL)) < 0)
        goto end;
    for (int i = 0; i < frames; i++) {
        f->width = f->height = 64;
        f->format = AV_PIX_FMT_GRAY8;
        f->pts = i;
        f->duration = 1;
        ret = av_frame_get_buffer(f, 0);
        if (ret < 0)
            goto end;
        memset(f->data[0], i, f->linesize[0] * f->height);
        ret = av_buffersrc_add_frame_flags(src, f, push ? AV_BUFFERSRC_FLAG_PUSH : 0);
        if (ret < 0)
            goto end;
    }
    ret = av_buffersrc_close(src, frames, AV_BUFFERSRC_FLAG_PUSH);
    if (ret < 0)
        goto end;
    for (int i = 0; i < frames; i++) {
        ret = av_buffersink_get_frame_flags(sink, f, AV_BUFFERSINK_FLAG_NO_REQUEST);
        if (ret < 0)
            goto end;
        if (f->pts != i || f->data[0][0] != i) {
            ret = AVERROR_INVALIDDATA;
            goto end;
        }
        av_frame_unref(f);
    }
    ret = av_buffersink_get_frame_flags(sink, f, AV_BUFFERSINK_FLAG_NO_REQUEST);
    if (ret == AVERROR_EOF)
        ret = 0;
    else if (ret >= 0)
        ret = AVERROR_INVALIDDATA;
end:
    av_frame_free(&f);
    avfilter_graph_free(&graph);
    return ret;
}

int main(void)
{
    int count = 0;

    for (int push = 0; push < 2; push++) {
        for (int maxframes = 1; maxframes <= 2; maxframes++) {
            for (int n = 0; n <= 12; n++) {
                int ret = check_push(n, maxframes, push);
                if (ret < 0) {
                    fprintf(stderr, "frames=%d maxframes=%d push=%d: %s\n",
                            n, maxframes, push, av_err2str(ret));
                    return 1;
                }
                count++;
            }
        }
    }
    printf("%d push-mode checks passed\n", count);
    return 0;
}
