/* Replay the nine deadline cases from the lab report with a simulated clock.
 * The controller sees the same receive and processing time for each event. */
#include "gateway.h"
#include <assert.h>
#include <stdio.h>

typedef struct {
    const char *name;
    peer_t sender;
    const char *reply;
    int deadline;
    phase_t waiting, accepted, timeout;
} boundary_t;

static const boundary_t cases[] = {
    {"READY",  NODE_B, "READY 9 27",             4200, WAIT_READY,  WAIT_DONE,   READY_TIMEOUT},
    {"DONE",   NODE_A, "DONE 7 27 ON",           4250, WAIT_DONE,   WAIT_RESULT, DONE_TIMEOUT},
    {"RESULT", NODE_B, "RESULT 9 27 OK ON 2480", 4300, WAIT_RESULT, OK_LIGHT,    RESULT_TIMEOUT}
};

static bool accept_frame(const frame_t *frame, void *context)
{
    (void)frame;
    (void)context;
    return true;
}

static void deliver(gateway_t *g, int ms, peer_t from, const char *packet)
{
    gw_step(g, from, packet, ms, ms);
}

static void check(const boundary_t *test, int offset)
{
    gateway_t g;
    gw_init(&g, 3, 0, accept_frame, NULL);
    deliver(&g, 2100, NODE_A, "HB A 7 18000");
    deliver(&g, 2110, NODE_B, "HB B 9 16000");
    deliver(&g, 2200, PC, "REQ 3 27 ON");
    if (test->waiting != WAIT_READY)
        deliver(&g, 2250, NODE_B, "READY 9 27");
    if (test->waiting == WAIT_RESULT)
        deliver(&g, 2300, NODE_A, "DONE 7 27 ON");

    const int t = test->deadline + offset;
    deliver(&g, t - 1000, TICK, NULL);
    deliver(&g, 4000, NODE_A, "HB A 7 19900");
    assert(g.phase == test->waiting && g.deadline == test->deadline);
    deliver(&g, t, test->sender, test->reply);
    assert(g.phase == (offset < 0 ? test->accepted : test->timeout));
    assert(g.sent == (test->waiting != WAIT_READY || offset < 0));
    assert(g.adc == (test->waiting == WAIT_RESULT && offset < 0 ? 2480 : -1));
    printf("PASS %-6s at %d ms (%+d ms) -> %s\n", test->name, t, offset,
           offset < 0 ? "accepted" : "timeout");
}

int main(void)
{
    for (size_t i = 0; i < sizeof cases / sizeof cases[0]; ++i)
        for (int delta = -1; delta <= 1; ++delta)
            check(&cases[i], delta);
    return 0;
}
