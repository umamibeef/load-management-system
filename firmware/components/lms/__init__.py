"""ESPHome component for the Load Management System (LMS). One component, two roles: remote_unit and base_unit."""
import esphome.codegen as cg
from esphome.components import i2c
from esphome.components.lcd_pcf8574.display import PCF8574LCDDisplay
from esphome.components.esp32 import add_partition, include_builtin_idf_component, only_on_variant
from esphome.components.esp32.const import VARIANT_ESP32S3
import esphome.config_validation as cv
from esphome.const import CONF_DISPLAY_ID, CONF_ID, CONF_RX_PIN, CONF_TX_PIN
from esphome import pins

DEPENDENCIES = ["esp32"]
CONF_SHED_PIN = "shed_pin"
ns = cg.esphome_ns.namespace("lms")
RemoteUnit = ns.class_("RemoteUnit", cg.Component, i2c.I2CDevice)
BaseUnit = ns.class_("BaseUnit", cg.Component)


def _count_sockets(config):
    """The base unit keeps one connection to the inverter."""
    if config["role"] == "base_unit":
        from esphome.components import socket

        socket.consume_sockets(1, "lms")(config)
    return config


CONFIG_SCHEMA = cv.All(
    cv.typed_schema(
        {
            "remote_unit": cv.Schema(
                {
                    cv.GenerateID(): cv.declare_id(RemoteUnit),
                    cv.Required(CONF_DISPLAY_ID): cv.use_id(PCF8574LCDDisplay),
                }
            ).extend(cv.COMPONENT_SCHEMA).extend(i2c.i2c_device_schema(0x74)),
            "base_unit": cv.Schema(
                {
                    cv.GenerateID(): cv.declare_id(BaseUnit),
                    cv.Required(CONF_TX_PIN): pins.internal_gpio_output_pin_number,
                    cv.Required(CONF_RX_PIN): pins.internal_gpio_input_pin_number,
                    cv.Required(CONF_SHED_PIN): pins.internal_gpio_input_pin_number,
                }
            ).extend(cv.COMPONENT_SCHEMA),
        },
        key="role",
    ),
    only_on_variant(supported=[VARIANT_ESP32S3]),
    _count_sockets,
)


async def to_code(config):
    include_builtin_idf_component("driver")
    include_builtin_idf_component("esp_driver_twai")
    add_partition("settings", "data", 0x40, 0x100000)
    var = cg.new_Pvariable(config[CONF_ID])
    await cg.register_component(var, config)
    if config["role"] == "remote_unit":
        cg.add_define("USE_LMS_REMOTE")
        include_builtin_idf_component("esp_adc")
        include_builtin_idf_component("esp_driver_ledc")
        include_builtin_idf_component("esp_driver_spi")
        await i2c.register_i2c_device(var, config)
        cg.add(var.set_display(await cg.get_variable(config[CONF_DISPLAY_ID])))
    else:
        cg.add_define("USE_LMS_BASE")
        add_partition("history", "data", 0x41, 0x200000)
        cg.add(var.set_pins(config[CONF_TX_PIN], config[CONF_RX_PIN], config[CONF_SHED_PIN]))
