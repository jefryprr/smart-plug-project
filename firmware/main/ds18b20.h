#ifndef DS18B20_H
#define DS18B20_H

#include <stdbool.h>
#include "esp_err.h"
#include "driver/gpio.h"

#ifdef __cplusplus
extern "C" {
#endif

/*
 * Minimal 1-Wire DS18B20 driver for a single sensor on a dedicated GPIO.
 *
 * Hardware:
 *   - DQ  -> GPIO (open-drain, external 4.7k pull-up to 3.3 V REQUIRED)
 *   - VDD -> 3.3 V
 *   - GND -> GND
 *
 * Do not use parasite power. Do not connect this sensor to the mains side.
 * This is a monitoring sensor, not a safety-rated thermal protector.
 */
esp_err_t ds18b20_init(gpio_num_t pin);

/* Returns true only if reset/presence, scratchpad read, and CRC all pass. */
bool ds18b20_read_celsius(float *out_celsius);

#ifdef __cplusplus
}
#endif

#endif /* DS18B20_H */
