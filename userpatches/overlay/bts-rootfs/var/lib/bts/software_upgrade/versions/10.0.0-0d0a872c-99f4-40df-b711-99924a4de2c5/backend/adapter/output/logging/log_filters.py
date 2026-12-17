
TEMPERATURE_CHANGED_FILTER = "TEMPERATURE_CHANGED"


def filter_messages(filters, message: str, subsystem: str) -> bool:
    """
    Filters log messages based on subsystem and prefix

    Uses `startswith()` for efficient string matching instead of JSON parsing for performance reasons.

    Args:
        filters (list): Filters indicating which types of log entries to target.
        message (str): The full log message to evaluate.
        subsystem (str): The origin of the log message

    Returns:
        bool: True if the message matches the specified criteria, according to the filters. False otherwise.
    """
    to_filter = False
    if TEMPERATURE_CHANGED_FILTER in filters:
        rotor_prefix = ("received from reaction_rotor: "
                        "{\"type\":\"reaction_rotor_heater_temperature_changed\", \"status\": \"ok\"")
        arm_prefix = ("received from pipette_arm: "
                      "{\"type\":\"dcdc_temperature_changed\", \"status\": \"ok\"")
        peltier_prefix = ("received from reaction_rotor: "
                          "{\"type\":\"peltier_temperature_changed\", \"status\": \"ok\"")

        if subsystem == "reaction_rotor" and (message.startswith(rotor_prefix) or message.startswith(peltier_prefix)):
            to_filter = True
        elif subsystem == "pipette_arm" and message.startswith(arm_prefix):
            to_filter = True

    return to_filter
