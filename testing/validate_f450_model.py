#!/usr/bin/env python3
"""Validate the active MARV F450 Gazebo surrogate model."""

from __future__ import annotations

import math
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:  # pragma: no cover - Python < 3.11 fallback.
    tomllib = None


REPO_ROOT = Path(__file__).resolve().parents[1]
MODEL_SDF = REPO_ROOT / "models" / "marv_f450" / "model.sdf"
AIRFRAME_TOML = (
    REPO_ROOT / "config" / "airframes" / "f450_xing2_2809_1045_4s_v0.toml"
)

MASS_KG = 1.338
GRAVITY = 9.80665
HOVER_PER_MOTOR_N = 3.280
HOVER_TOTAL_N = MASS_KG * GRAVITY
A = 0.160867
GAMMA = 0.016

EXPECTED_MOTORS = {
    0: {
        "esc_output": 1,
        "name": "rear_right",
        "link": "rotor_0",
        "joint": "rotor_0_joint",
        "position": (-A, -A, 0.0),
        "spin": "cw",
    },
    1: {
        "esc_output": 2,
        "name": "front_right",
        "link": "rotor_1",
        "joint": "rotor_1_joint",
        "position": (A, -A, 0.0),
        "spin": "ccw",
    },
    2: {
        "esc_output": 3,
        "name": "rear_left",
        "link": "rotor_2",
        "joint": "rotor_2_joint",
        "position": (-A, A, 0.0),
        "spin": "ccw",
    },
    3: {
        "esc_output": 4,
        "name": "front_left",
        "link": "rotor_3",
        "joint": "rotor_3_joint",
        "position": (A, A, 0.0),
        "spin": "cw",
    },
}


def fail(message: str) -> None:
    raise AssertionError(message)


def close(actual: float, expected: float, tol: float, label: str) -> None:
    if not math.isclose(actual, expected, abs_tol=tol):
        fail(f"{label}: expected {expected}, got {actual}")


def parse_pose(text: str | None) -> tuple[float, float, float, float, float, float]:
    values = [float(part) for part in (text or "0 0 0 0 0 0").split()]
    if len(values) == 3:
        values.extend([0.0, 0.0, 0.0])
    if len(values) != 6:
        fail(f"pose must have 3 or 6 values, got {values}")
    return tuple(values)  # type: ignore[return-value]


def child_text_float(element: ET.Element, path: str) -> float:
    node = element.find(path)
    if node is None or node.text is None:
        fail(f"missing required XML path {path}")
    return float(node.text)


def load_model() -> ET.Element:
    root = ET.parse(MODEL_SDF).getroot()
    model = root.find("model")
    if model is None:
        fail("model.sdf does not contain a model element")
    return model


def validate_no_active_x500(model: ET.Element) -> None:
    raw = MODEL_SDF.read_text(encoding="utf-8").lower()
    for forbidden in ("model://x500", "x500_base", "1345_prop", "5010"):
        if forbidden in raw:
            fail(f"active F450 SDF still contains X500 token: {forbidden}")
    if model.find("include") is not None:
        fail("active F450 SDF must be standalone, not an included X500 model")


def validate_mass_and_inertia(model: ET.Element) -> None:
    total_mass = 0.0
    weighted_com = [0.0, 0.0, 0.0]

    for link in model.findall("link"):
        link_pose = parse_pose(link.findtext("pose"))
        inertial = link.find("inertial")
        if inertial is None:
            fail(f"link {link.get('name')} is missing an inertial block")
        mass = child_text_float(inertial, "mass")
        inertial_pose = parse_pose(inertial.findtext("pose"))
        total_mass += mass
        for axis in range(3):
            weighted_com[axis] += mass * (link_pose[axis] + inertial_pose[axis])

    close(total_mass, MASS_KG, 1e-9, "total model mass")
    com = tuple(value / total_mass for value in weighted_com)
    close(com[0], 0.0, 1e-6, "combined COM x")
    close(com[1], 0.0, 1e-6, "combined COM y")
    if com[2] >= 0.0:
        fail(f"combined COM z must be negative, got {com[2]}")

    base = model.find("link[@name='base_link']/inertial")
    if base is None:
        fail("base_link inertial is missing")
    close(parse_pose(base.findtext("pose"))[2], -0.013, 1e-9, "base_link COM z")
    close(child_text_float(base, "inertia/ixx"), 0.010, 1e-12, "ixx")
    close(child_text_float(base, "inertia/iyy"), 0.011, 1e-12, "iyy")
    close(child_text_float(base, "inertia/izz"), 0.019, 1e-12, "izz")


def validate_motor_layout(model: ET.Element) -> None:
    plugins: dict[int, ET.Element] = {}
    for plugin in model.findall("plugin"):
        motor_number = plugin.findtext("motorNumber")
        if motor_number is not None:
            plugins[int(motor_number)] = plugin

    if set(plugins) != set(EXPECTED_MOTORS):
        fail(f"expected motor numbers {sorted(EXPECTED_MOTORS)}, got {sorted(plugins)}")

    for motor_number, expected in EXPECTED_MOTORS.items():
        link = model.find(f"link[@name='{expected['link']}']")
        if link is None:
            fail(f"missing rotor link {expected['link']}")
        pose = parse_pose(link.findtext("pose"))
        for axis, (actual, want) in enumerate(zip(pose[:3], expected["position"])):
            close(actual, want, 1e-9, f"{expected['link']} pose axis {axis}")

        plugin = plugins[motor_number]
        if plugin.findtext("linkName") != expected["link"]:
            fail(f"motor {motor_number} linkName mismatch")
        if plugin.findtext("jointName") != expected["joint"]:
            fail(f"motor {motor_number} jointName mismatch")
        if (plugin.findtext("turningDirection") or "").lower() != expected["spin"]:
            fail(f"motor {motor_number} spin mismatch")
        close(float(plugin.findtext("timeConstantUp") or "nan"), 0.030, 1e-12, "timeConstantUp")
        close(float(plugin.findtext("timeConstantDown") or "nan"), 0.050, 1e-12, "timeConstantDown")
        close(float(plugin.findtext("maxRotVelocity") or "nan"), 1100.0, 1e-12, "maxRotVelocity")
        close(float(plugin.findtext("motorConstant") or "nan"), 8.26e-6, 1e-12, "motorConstant")
        close(float(plugin.findtext("momentConstant") or "nan"), GAMMA, 1e-12, "momentConstant")

        prop_radius = child_text_float(link, "visual[@name='prop_disk_visual']/geometry/cylinder/radius")
        close(prop_radius, 0.127, 1e-12, f"{expected['link']} prop radius")


def allocate(thrusts: tuple[float, float, float, float]) -> tuple[float, float, float, float]:
    t1, t2, t3, t4 = thrusts
    fz = t1 + t2 + t3 + t4
    mx = -A * t1 - A * t2 + A * t3 + A * t4
    my = A * t1 - A * t2 + A * t3 - A * t4
    mz = GAMMA * t1 - GAMMA * t2 - GAMMA * t3 + GAMMA * t4
    return fz, mx, my, mz


def validate_allocation_signs() -> None:
    fz, mx, my, mz = allocate((HOVER_PER_MOTOR_N,) * 4)
    close(fz, 13.120, 0.002, "hover Fz from documented per-motor thrust")
    close(HOVER_TOTAL_N, 13.121, 0.001, "hover Fz from mass * gravity")
    close(mx, 0.0, 1e-12, "hover Mx")
    close(my, 0.0, 1e-12, "hover My")
    close(mz, 0.0, 1e-12, "hover Mz")

    _, mx, _, _ = allocate((3.0, 3.0, 4.0, 4.0))
    if mx <= 0:
        fail(f"roll sign check expected positive Mx, got {mx}")
    _, _, my, _ = allocate((4.0, 3.0, 4.0, 3.0))
    if my <= 0:
        fail(f"pitch sign check expected positive My, got {my}")
    _, _, _, mz = allocate((4.0, 3.0, 3.0, 4.0))
    if mz <= 0:
        fail(f"yaw sign check expected positive Mz, got {mz}")


def validate_sensor_orientation_and_schema(model: ET.Element) -> None:
    for sensor in model.findall(".//sensor"):
        name = sensor.get("name")
        if sensor.find("gz_frame_id") is not None:
            fail(f"sensor {name} uses unsupported gz_frame_id in SDF 1.9")
        if sensor.find("frame_id") is not None:
            fail(f"sensor {name} uses frame_id before upgrading to SDF 1.12")

    imu = model.find("link[@name='base_link']/sensor[@name='imu_sensor']")
    mag = model.find("link[@name='base_link']/sensor[@name='magnetometer_sensor']")
    if imu is None or mag is None:
        fail("base_link must have both IMU and magnetometer sensors")

    for axis, value in enumerate(parse_pose(imu.findtext("pose"))):
        close(value, 0.0, 1e-12, f"IMU pose axis {axis}")
    mag_pose = parse_pose(mag.findtext("pose"))
    close(mag_pose[3], math.pi, 1e-8, "magnetometer roll")
    close(mag_pose[4], 0.0, 1e-12, "magnetometer pitch")
    close(mag_pose[5], 0.0, 1e-12, "magnetometer yaw")


def validate_airframe_profile() -> None:
    if not AIRFRAME_TOML.exists():
        fail(f"missing airframe profile {AIRFRAME_TOML}")
    if tomllib is None:
        print("Skipping TOML parse: tomllib is unavailable on this Python.")
        return

    with AIRFRAME_TOML.open("rb") as handle:
        data = tomllib.load(handle)

    airframe = data["airframe"]
    if airframe["name"] != "f450_xing2_2809_1045_4s_v0":
        fail("airframe profile name mismatch")
    if airframe["frame"] != "FLU":
        fail("airframe profile frame must be FLU")
    close(airframe["mass_kg"], MASS_KG, 1e-12, "airframe profile mass")
    close(airframe["motor_xy_m"], A, 1e-12, "airframe profile motor_xy_m")
    close(data["motor_model"]["max_thrust_per_motor_n"], 10.0, 1e-12, "max thrust")
    close(data["motor_model"]["yaw_moment_per_thrust_m"], GAMMA, 1e-12, "yaw gamma")

    motors = sorted(data["motors"], key=lambda motor: motor["esc_output"])
    for motor, expected in zip(motors, EXPECTED_MOTORS.values()):
        if motor["name"] != expected["name"]:
            fail(f"airframe profile motor name mismatch for output {expected['esc_output']}")
        if motor["spin"].lower() != expected["spin"]:
            fail(f"airframe profile spin mismatch for output {expected['esc_output']}")
        for axis, (actual, want) in enumerate(zip(motor["position_m"], expected["position"])):
            close(actual, want, 1e-12, f"airframe profile motor axis {axis}")


def main() -> int:
    model = load_model()
    checks = [
        ("active X500 removal", lambda: validate_no_active_x500(model)),
        ("mass, COM, inertia", lambda: validate_mass_and_inertia(model)),
        ("motor layout and thrust model", lambda: validate_motor_layout(model)),
        ("allocation hover/signs", validate_allocation_signs),
        ("sensor orientation and schema", lambda: validate_sensor_orientation_and_schema(model)),
        ("airframe profile", validate_airframe_profile),
    ]

    for label, check in checks:
        check()
        print(f"PASS {label}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except AssertionError as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        raise SystemExit(1)
