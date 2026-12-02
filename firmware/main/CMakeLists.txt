idf_component_register(
    SRCS "app_main.c" "time_service.c" "status_rgb.c" "ds18b20.c"
    INCLUDE_DIRS "."
    REQUIRES smartplug_core esp_driver_gpio nvs_flash esp_timer lwip esp_rom
)
