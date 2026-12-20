"""Rail buttons on the rocket, and rail length and angle for the flight."""


def add_rail_buttons(rocket, p):
    buttons = p["launch"]["rail"]["buttons"]
    rocket.set_rail_buttons(
        upper_button_position=buttons["upper_position_m"],
        lower_button_position=buttons["lower_position_m"],
        angular_position=buttons.get("angular_position_deg", 45),
    )


def flight_settings(p):
    """Rail settings in the form RocketPy's Flight wants them."""
    r = p["launch"]["rail"]
    return {
        "rail_length": r["length_m"],
        "inclination": r["angle_deg"],  # 90 = straight up
        "heading": r["heading_deg"],  # compass direction the rail points, 0 = north
    }
