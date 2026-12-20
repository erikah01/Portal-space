"""Adds the drogue and main parachutes.

The recovery team gives Cd times area (cd_s_m2) and when each parachute opens.
Parachute sizing stays outside the simulator.
"""


def add_parachutes(rocket, p):
    rec = p["recovery"]
    if not rec.get("enabled", True):
        return
    for chute in rec.get("parachutes", []):
        deploy = chute["deploy_at"]
        # "apogee", or a number: height above ground [m] on the way down
        trigger = "apogee" if deploy == "apogee" else float(deploy)
        rocket.add_parachute(
            name=chute["name"],
            cd_s=chute["cd_s_m2"],
            trigger=trigger,
            lag=chute.get("lag_s", 0.0),
        )
