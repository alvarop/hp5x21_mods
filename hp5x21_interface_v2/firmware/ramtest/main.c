// Display test over USB serial, runs entirely from RAM. Type "help".
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "pico/stdlib.h"
#include "hardware/adc.h"

enum { LED = 1, A4_EN = 2, OE_N = 3 };
#define BUS_MASK 0x0ffffff0u
// IO0 (units) .. IO5, bits A B C D
static const uint8_t pins[6][4] = {{26,25,24,27},{6,8,10,4},{7,9,11,5},{23,19,17,21},{15,12,14,13},{16,20,22,18}};
static bool on, ours, counting, clocking;
static uint32_t clock_base;   // seconds since midnight when time_us_64() was 0
static int step;

static float rail(int ch) {
    adc_select_input(ch);
    uint32_t t = 0;
    for (int i = 0; i < 64; i++) t += adc_read();
    return t / 64.0f / 4095 * 3.3f * 2;
}
static void digit(int d, int v) {
    for (int b = 0; b < 4; b++) gpio_put(pins[d][b], (v >> b) & 1);
}
static void show(const char *s) {  // right aligned, non-digits blank
    int n = strlen(s);
    for (int d = 0; d < 6; d++) {
        char c = d < n ? s[n - 1 - d] : ' ';
        digit(d, c >= '0' && c <= '9' ? c - '0' : 0xF);
    }
}
static void off(void) {
    gpio_put(OE_N, 1); gpio_put(A4_EN, 0);
    on = ours = counting = clocking = false;
}
static void power_on(void) {
    if (on) return;
    float v = rail(3);
    if (v < 4.4f) {
        if (v > 1.0f) { printf("ERR +5V_A4 is %.2f V, neither off nor powered\n", v); return; }
        gpio_put(A4_EN, 1); ours = true;
        sleep_ms(50); v = rail(3);
        if (v < 4.4f) { off(); printf("ERR +5V_A4 only reached %.2f V, switched off\n", v); return; }
    }
    gpio_put(OE_N, 0); on = true;
    printf("ok on, +5V_A4 %.2f V from %s\n", v, ours ? "this board" : "the counter");
}
static void command(char *s) {
    if (strcmp(s, "on") && strcmp(s, "status")) counting = clocking = false;
    if (!strcmp(s, "on")) power_on();
    else if (!strcmp(s, "off")) { off(); printf("ok off\n"); }
    else if (!strcmp(s, "status")) printf("ok %s, +5V %.2f V, +5V_A4 %.2f V\n", on ? "on" : "off", rail(2), rail(3));
    else if (!strcmp(s, "count")) { show(""); step = 0; counting = true; printf("ok counting\n"); }
    else if (!strcmp(s, "high")) { gpio_put_masked(BUS_MASK, BUS_MASK); printf("ok all outputs high\n"); }
    else if (!strcmp(s, "low")) { gpio_put_masked(BUS_MASK, 0); printf("ok all outputs low\n"); }
    else if (!strncmp(s, "clock ", 6) && strlen(s) == 12) {  // clock HHMMSS, 24 h; the board keeps time from here
        int t = atoi(s + 6), now = t / 10000 * 3600 + t / 100 % 100 * 60 + t % 100;
        clock_base = (now + 86400 - (uint32_t)(time_us_64() / 1000000 % 86400)) % 86400;
        clocking = true; printf("ok clock\n");
    }
    else if (!strncmp(s, "set", 3) && (s[3] == ' ' || !s[3])) { show(s[3] ? s + 4 : ""); printf("ok\n"); }
    else printf("on | off | status | set 123456 | count | clock HHMMSS | high | low\n");
}
int main(void) {
    gpio_init(A4_EN); gpio_put(A4_EN, 0); gpio_set_dir(A4_EN, 1);
    gpio_init(OE_N); gpio_put(OE_N, 1); gpio_set_dir(OE_N, 1);
    gpio_init(LED); gpio_set_dir(LED, 1);
    for (int g = 4; g < 28; g++) { gpio_init(g); gpio_put(g, 1); gpio_set_dir(g, 1); }
    adc_init(); adc_gpio_init(42); adc_gpio_init(43);
    stdio_init_all();
    char line[32]; int n = 0;
    absolute_time_t next = get_absolute_time();
    for (;;) {
        int c = getchar_timeout_us(1000);
        if (c == '\r' || c == '\n') { line[n] = 0; if (n) command(line); n = 0; }
        else if (c >= 32 && n < (int)sizeof line - 1) line[n++] = c;
        if (on && rail(3) < 4.2f) { off(); printf("ERR +5V_A4 dropped, switched off\n"); }
        if (clocking) {
            static uint32_t last = 86400;
            uint32_t t = (clock_base + (uint32_t)(time_us_64() / 1000000 % 86400)) % 86400;
            if (t != last) {
                char b[8]; last = t;
                snprintf(b, sizeof b, "%02u%02u%02u", (unsigned)(t / 3600 % 24), (unsigned)(t / 60 % 60), (unsigned)(t % 60));
                show(b);
            }
        }
        if (time_reached(next)) {
            next = make_timeout_time_ms(250);
            gpio_xor_mask(1u << LED);
            if (counting) {  // 10 steps per digit, then blank
                int d = step / 11, v = step % 11;
                digit(d, v < 10 ? v : 0xF);
                step = (step + 1) % 66;
            }
        }
    }
}
