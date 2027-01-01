"""ESPHome component: reads one SolarEdge inverter over Modbus TCP for the LMS base unit. Used by my-base-unit.yaml."""
import esphome.codegen as cg
from esphome.components import socket
from esphome.components.lms import BaseUnit
import esphome.config_validation as cv
from esphome.const import CONF_ADDRESS, CONF_ID, CONF_PORT

DEPENDENCIES = ["lms", "network"]
AUTO_LOAD = ["socket"]
CONF_BASE_ID = "base_id"
SolarEdge = cg.esphome_ns.namespace("lms_solaredge").class_("SolarEdge", cg.Component)


def _count_sockets(config):
    socket.consume_sockets(1, "solaredge")(config)
    return config


CONFIG_SCHEMA = cv.All(
    cv.Schema(
        {
            cv.GenerateID(): cv.declare_id(SolarEdge),
            cv.GenerateID(CONF_BASE_ID): cv.use_id(BaseUnit),
            cv.Required(CONF_ADDRESS): cv.ipv4address,
            cv.Optional(CONF_PORT, default=1502): cv.port,
        }
    ).extend(cv.COMPONENT_SCHEMA),
    _count_sockets,
)


async def to_code(config):
    cg.add_define("USE_LMS_SOLAREDGE")
    var = cg.new_Pvariable(config[CONF_ID])
    await cg.register_component(var, config)
    cg.add(var.set_base(await cg.get_variable(config[CONF_BASE_ID])))
    cg.add(var.set_address(str(config[CONF_ADDRESS]), config[CONF_PORT]))
