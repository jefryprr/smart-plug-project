#include "ds18b20.h"

#include <stdint.h>
#include <string.h>

#include "esp_rom_sys.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

#define DS18B20_CMD_SKIP_ROM 0xCC
#define DS18B20_CMD_CONVERT_T 0x44
#define DS18B20_CMD_READ_SCRATCHPAD 0xBE
#define DS18B20_CONVERSION_MS 750

static gpio_num_t s_pin = GPIO_NUM_NC;

static void ow_drive_low(void)
{
    gpio_set_level(s_pin, 0);
}

static void ow_release(void)
{
    gpio_set_level(s_pin, 1);
}

static bool ow_reset(void)
{
    ow_drive_low();
    esp_rom_delay_us(480);
    ow_release();
    esp_rom_delay_us(70);
    const bool presence = gpio_get_level(s_pin) == 0;
    esp_rom_delay_us(410);
    return presence;
}

static void ow_write_bit(bool one)
{
    ow_drive_low();
    if (one) {
        esp_rom_delay_us(6);
        ow_release();
        esp_rom_delay_us(64);
    } else {
        esp_rom_delay_us(60);
        ow_release();
        esp_rom_delay_us(10);
    }
}

static bool ow_read_bit(void)
{
    ow_drive_low();
    esp_rom_delay_us(3);
    ow_release();
    esp_rom_delay_us(10);
    const bool bit = gpio_get_level(s_pin) != 0;
    esp_rom_delay_us(53);
    return bit;
}

static void ow_write_byte(uint8_t value)
{
    for (uint8_t i = 0; i < 8; i++) {
        ow_write_bit((value & 0x01u) != 0);
        value >>= 1;
    }
}

static uint8_t ow_read_byte(void)
{
    uint8_t value = 0;
    for (uint8_t i = 0; i < 8; i++) {
        if (ow_read_bit()) {
            value |= (uint8_t)(1u << i);
        }
    }
    return value;
}

static uint8_t crc8_dallas(const uint8_t *data, size_t length)
{
    uint8_t crc = 0;
    for (size_t i = 0; i < length; i++) {
        uint8_t byte = data[i];
        for (uint8_t bit = 0; bit < 8; bit++) {
            const uint8_t mix = (uint8_t)((crc ^ byte) & 0x01u);
            crc >>= 1;
            if (mix) {
                crc ^= 0x8Cu;
            }
            byte >>= 1;
        }
    }
    return crc;
}

esp_err_t ds18b20_init(gpio_num_t pin)
{
    if (pin < 0) {
        return ESP_ERR_INVALID_ARG;
    }
    s_pin = pin;

    gpio_config_t config = {
        .pin_bit_mask = (1ULL << pin),
        .mode = GPIO_MODE_INPUT_OUTPUT_OD,
        .pull_up_en = GPIO_PULLUP_ENABLE,
        .pull_down_en = GPIO_PULLDOWN_DISABLE,
        .intr_type = GPIO_INTR_DISABLE,
    };
    esp_err_t err = gpio_config(&config);
    if (err != ESP_OK) {
        return err;
    }
    ow_release();
    vTaskDelay(pdMS_TO_TICKS(2));

    if (!ow_reset()) {
        return ESP_ERR_NOT_FOUND;
    }
    return ESP_OK;
}

bool ds18b20_read_celsius(float *out_celsius)
{
    if (s_pin == GPIO_NUM_NC || out_celsius == NULL) {
        return false;
    }

    if (!ow_reset()) {
        return false;
    }
    ow_write_byte(DS18B20_CMD_SKIP_ROM);
    ow_write_byte(DS18B20_CMD_CONVERT_T);
    vTaskDelay(pdMS_TO_TICKS(DS18B20_CONVERSION_MS));

    if (!ow_reset()) {
        return false;
    }
    ow_write_byte(DS18B20_CMD_SKIP_ROM);
    ow_write_byte(DS18B20_CMD_READ_SCRATCHPAD);

    uint8_t scratchpad[9];
    for (size_t i = 0; i < sizeof(scratchpad); i++) {
        scratchpad[i] = ow_read_byte();
    }
    if (crc8_dallas(scratchpad, 8) != scratchpad[8]) {
        return false;
    }

    const int16_t raw = (int16_t)(((uint16_t)scratchpad[1] << 8) | scratchpad[0]);
    *out_celsius = (float)raw / 16.0f;
    return true;
}
