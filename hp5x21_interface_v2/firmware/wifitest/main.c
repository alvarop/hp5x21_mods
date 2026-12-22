// Radio test over USB serial, runs entirely from RAM. Commands: scan (receive), ap (transmit), status.
// Leaves the display side off: A4_EN low, ~OE high.
#include <stdio.h>
#include <string.h>
#include "pico/stdlib.h"
#include "pico/cyw43_arch.h"

enum { LED = 1, A4_EN = 2, OE_N = 3 };
static int err = -999, found;

static int on_scan(void *env, const cyw43_ev_scan_result_t *r) {
    if (r) { found++; printf("  %4d dBm  ch %2d  %.*s\n", r->rssi, r->channel, r->ssid_len, r->ssid); }
    return 0;
}
static void command(const char *s) {
    if (err) { printf("ERR radio init failed: %d\n", err); return; }
    if (!strcmp(s, "scan")) {
        cyw43_wifi_scan_options_t o = {0};
        found = 0;
        int e = cyw43_wifi_scan(&cyw43_state, &o, NULL, on_scan);
        absolute_time_t t = make_timeout_time_ms(15000);
        while (!e && cyw43_wifi_scan_active(&cyw43_state) && !time_reached(t)) sleep_ms(50);
        printf("%s scan, error %d, %d results\n", !e && found ? "ok" : "ERR", e, found);
    } else if (!strcmp(s, "ap")) {
        if (!found) { printf("ERR run scan first, it must find something\n"); return; }
        cyw43_arch_enable_ap_mode("hp5321b-radio-test", "nixietube170", CYW43_AUTH_WPA2_AES_PSK);
        printf("ok look for the network hp5321b-radio-test on a phone (it will not give an address)\n");
    } else {
        uint8_t m[6] = {0};   // stays zero if the radio never answers
        int e = cyw43_wifi_get_mac(&cyw43_state, CYW43_ITF_STA, m);
        printf("%s radio, MAC read %d, vendor %02x:%02x:%02x\n", e || !(m[0] | m[1] | m[2]) ? "ERR no" : "ok", e, m[0], m[1], m[2]);
    }
}
int main(void) {
    gpio_init(A4_EN); gpio_put(A4_EN, 0); gpio_set_dir(A4_EN, 1);
    gpio_init(OE_N); gpio_put(OE_N, 1); gpio_set_dir(OE_N, 1);
    gpio_init(LED); gpio_set_dir(LED, 1);
    stdio_init_all();
    err = cyw43_arch_init();
    if (!err) cyw43_arch_enable_sta_mode();
    char line[32]; int n = 0;
    absolute_time_t next = get_absolute_time();
    for (;;) {
        int c = getchar_timeout_us(1000);
        if (c == '\r' || c == '\n') { line[n] = 0; if (n) command(line); n = 0; }
        else if (c >= 32 && n < (int)sizeof line - 1) line[n++] = c;
        if (time_reached(next)) { next = make_timeout_time_ms(err ? 100 : 500); gpio_xor_mask(1u << LED); }
    }
}
