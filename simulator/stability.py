"""Adds nose cone, fins and (optional) tail to the rocket.

RocketPy uses these shapes to calculate the centre of pressure and the
stability margin. Positions are in metres from the tail of the rocket.
"""


def add_surfaces(rocket, p):
    s = p["structures"]

    nose = s["nose"]
    rocket.add_nose(
        length=nose["length_m"],
        kind=nose.get("kind", "von karman"),
        position=s["length_m"],  # the tip of the nose is the top of the rocket
    )

    fins = s["fins"]
    rocket.add_trapezoidal_fins(
        n=int(fins["count"]),
        root_chord=fins["root_chord_m"],
        tip_chord=fins["tip_chord_m"],
        span=fins["span_m"],
        sweep_length=fins.get("sweep_length_m"),
        cant_angle=fins.get("cant_angle_deg", 0.0),
        position=fins["position_m"],  # front (top) edge of the fin root
    )

    tail = s.get("tail")
    if tail:
        rocket.add_tail(
            top_radius=s["radius_m"],
            bottom_radius=tail["bottom_radius_m"],
            length=tail["length_m"],
            position=tail["length_m"],  # top of the tail; the tail ends at the bottom of the rocket
        )
