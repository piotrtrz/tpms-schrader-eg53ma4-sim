#pragma once
#include <esp_secure_boot.h>
#include <esp_flash_encrypt.h>
#include <esp_efuse.h>
#include <esp_efuse_table.h>
#include <nvs.h>
#include <cstring>

#if !CONFIG_IDF_TARGET_ESP32C3 || !CONFIG_SECURE_BOOT_V2_RSA_ENABLED || \
    !CONFIG_SECURE_FLASH_ENCRYPTION_MODE_RELEASE || !CONFIG_NVS_ENCRYPTION || \
    !CONFIG_SECURE_ENABLE_SECURE_ROM_DL_MODE || CONFIG_SECURE_BOOT_ALLOW_JTAG || \
    CONFIG_SECURE_BOOT_BUILD_SIGNED_BINARIES || CONFIG_EFUSE_VIRTUAL || \
    !CONFIG_ESP_CONSOLE_NONE || CONFIG_LOG_DEFAULT_LEVEL || CONFIG_BOOTLOADER_LOG_LEVEL
#error "Unsafe production configuration"
#endif

inline bool productionReady(const char *serial) {
  if (!(esp_secure_boot_enabled() &&
         esp_get_flash_encryption_mode() == ESP_FLASH_ENC_MODE_RELEASE &&
         esp_efuse_read_field_bit(ESP_EFUSE_DIS_PAD_JTAG) &&
         esp_efuse_read_field_bit(ESP_EFUSE_DIS_USB_JTAG) &&
         esp_efuse_read_field_bit(ESP_EFUSE_ENABLE_SECURITY_DOWNLOAD))) return false;
  nvs_handle_t handle;
  if (nvs_open("factory", NVS_READONLY, &handle) != ESP_OK) return false;
  char label[19];
  size_t size = sizeof(label);
  const auto status = nvs_get_str(handle, "serial", label, &size);
  nvs_close(handle);
  return status == ESP_OK && size == strlen(serial) + 1 && !strcmp(label, serial);
}
