import csv
import math
from datetime import datetime, timezone, timedelta
import json
from pathlib import Path
import sys
from typing import Any, Self

import kaitaistruct
from pydantic import model_validator, BaseModel, field_serializer

from autel_drone_log import AutelDroneLog


class OpenDroneLogRecord(BaseModel):
    time_s: float
    lat: float
    lng: float
    alt_m: float
    distance_to_home_m: float
    height_m: float
    speed_ms: float
    velocity_x_ms: float
    velocity_y_ms: float
    velocity_z_ms: float
    battery_percent: int
    battery_voltage_v: float
    battery_temp_c: float | None  # I've had duff temp readings, so allow for skipping bogus values.
    cell_voltages: list[float]
    satellites: int
    rc_signal: int
    pitch_deg: float
    roll_deg: float
    yaw_deg: float
    gimbal_pitch_deg: float
    gimbal_roll_deg: float
    gimbal_yaw_deg: float
    rc_aileron: float
    rc_elevator: float
    rc_throttle: float
    rc_rudder: float
    is_photo: bool
    is_video: bool
    flight_mode: str
    battery_full_capacity_mah: int
    battery_remained_capacity_mah: int
    messages: str | None = None
    metadata: str | None = None

    @model_validator(mode="before")
    @classmethod
    def validate(cls, data: Any) -> Self:
        if "battery_temp_c" in data and data["battery_temp_c"] > 120.0:
            data["battery_temp_c"] = None

        return data

    @field_serializer("is_photo")
    def serialize_is_photo(self, v: bool) -> int:
        return int(v)

    @field_serializer("is_video")
    def serialize_is_video(self, v: bool) -> int:
        return int(v)

    def interpolate(self, other: OpenDroneLogRecord, t: float, in_photo: bool = False, in_video: bool = False) -> OpenDroneLogRecord:
        row = self.model_copy(deep=True)

        for name, field in OpenDroneLogRecord.model_fields.items():
            if field.annotation is float:
                val = getattr(self, name) + ((getattr(other, name) - getattr(self, name)) * t)
                setattr(row, name, val)
            elif field.annotation is int:
                val = getattr(self, name) + ((getattr(other, name) - getattr(self, name)) * t)
                setattr(row, name, int(round(val, 0)))

        row.is_photo = in_photo
        row.is_video = in_video

        return row


def deslugify(key: str) -> str:
    return key.replace("_", " ").title().strip()


def parse_stick_input(mode: int, left_stick_x: int, left_stick_y: int, right_stick_x: int, right_stick_y: int) -> tuple[
    float, float, float, float]:
    # Outputs in order:
    # Aileron
    # Elevator
    # Throttle
    # Rudder
    # Values are expected in the range (-100.0, 100.0)

    # For some reason the right stick is flipped? Dunno if that's an ODL problem, or whether it's just because ODL
    # favours DJI logs and so just takes what DJI throws at it.
    lx = ((left_stick_x - 1024.0) / 1024.0) * 100.0
    ly = ((left_stick_y - 1024.0) / 1024.0) * 100.0
    rx = -((right_stick_x - 1024.0) / 1024.0) * 100.0
    ry = -((right_stick_y - 1024.0) / 1024.0) * 100.0

    if mode == 1:
        return rx, ry, ly, lx
    elif mode == 2:
        return rx, ly, ry, lx

    return lx, ly, rx, ry


def parse_autel_format(input_path: Path, output_path: Path) -> None:
    print(input_path.stem)

    try:
        log = AutelDroneLog.from_file(input_path)
    except kaitaistruct.EndOfStreamError as e:
        print(e)
        return

    metadata = {
        "drone_model": "Autel EVO II v3",
        "drone_serial": log.header.drone_serial.strip("\x00"),
        "battery_serial": log.header.battery_serial.strip("\x00"),
        "start_time": datetime.fromtimestamp(log.header.start_time_ms / 1000.0,
                                             tz=timezone(timedelta(hours=log.header.timezone))).isoformat(),
    }

    # This can happen if the drone firmware crashes and it hasn't had time to update the log header.
    if metadata["drone_serial"] == "":
        print("Invalid log file")
        return

    # Not seen this in the wild, but can't hurt to be explicit.
    if metadata["battery_serial"] == "":
        metadata["battery_serial"] = "Unknown battery"

    # There are two main types of record: full and base. Base records are odd because they are about 4 times more frequent
    # than full, but often have identical latitude and longitudes as the previous full record but with a different
    # timestamp. Becuase of this it causes the location of the drone to create a stair-step effect where the altitude
    # varies but the horizontal position stays fixed.
    # So instead of parsing base records and getting jaggies, just parse full records.
    full_records: list[tuple[int, AutelDroneLog.RecordT]] = [(r.body.mission_time_ms, r) for r in log.records if r.record_type == 0]

    # Photo records will get interpolated between the previous and next fill record.
    photo_records: list[tuple[int, AutelDroneLog.RecordT]] = [(r.body.timestamp - log.header.start_time_ms, r) for r in log.records if r.record_type == 14]

    # ODL requires video records to be just the rising edge.
    # Autel inserts the record when the video has finished but with the timestamp of when it was started.
    video_records: list[tuple[int, AutelDroneLog.RecordT]] = [(r.body.timestamp - log.header.start_time_ms, r) for r in log.records if r.record_type == 15]

    # So we create a list of tuples, the first element being the mission time of the event.
    full_records.extend(photo_records)
    full_records.extend(video_records)
    # Then sort them chronologically.
    records = sorted(full_records, key=lambda r: r[0])

    # This feels a bit hacky, and if I had the time and inclination I would reimplement it.
    # Simply sets a flag if a record's mission time is before the end of the video.
    current_video_end_mission_time = -1

    # We don't seem to get any messages from the controller in the log, so put in flight mode changes in the messages.
    last_flight_mode = None
    rows = []
    messages = []

    with open(output_path, "w", newline="") as csvfile:
        first_row = True
        writer = csv.DictWriter(csvfile, fieldnames=list(OpenDroneLogRecord.model_json_schema()["properties"].keys()))
        writer.writeheader()

        for idx in range(len(records)):
            record = records[idx]

            in_video = record[0] < current_video_end_mission_time

            if record[1].record_type == 0:
                if first_row:
                    # TODO: Find a better way of doing this.
                    metadata["cycle_count"] = record[1].body.configuration.power_info.battery_discharge_count
                    first_row = False

                r = build_odl_record(record[1].body, in_video)
            elif record[1].record_type in [14, 15]:
                # Sometimes we have two photographs taken in between two regular records,
                # so ensure we get the right records to interpolate between.
                next_idx = idx + 1
                while records[next_idx][1].record_type != 0:
                    next_idx += 1

                if next_idx >= len(records):
                    break

                after_record = records[next_idx][1]

                prev_idx = idx - 1
                while records[prev_idx][1].record_type != 0:
                    prev_idx -= 1

                if prev_idx < 0:
                    break

                if record[1].record_type == 15:
                    # Set the end of the video in mission time.
                    current_video_end_mission_time = record[0] + (record[1].body.duration_s * 1000)

                before_record = records[prev_idx][1]

                t = (record[0] - before_record.body.mission_time_ms) / (
                        after_record.body.mission_time_ms - before_record.body.mission_time_ms)
                before = build_odl_record(before_record.body, in_video)
                after = build_odl_record(after_record.body, in_video)
                r = before.interpolate(after, t, record[1].record_type == 14, in_video)

            if last_flight_mode != r.flight_mode:
                last_flight_mode = r.flight_mode
                message = {
                    "timestamp_ms": int(r.time_s * 1000.0),
                    "type": "tip",
                    "message": f"Flight mode changed to {r.flight_mode}"
                }
                messages.append(message)

            rows.append(r.model_dump())

        rows[0]["metadata"] = json.dumps(metadata)
        rows[0]["messages"] = json.dumps(messages)
        writer.writerows(rows)


def build_odl_record(record: AutelDroneLog.FullRecordT, in_video: bool) -> OpenDroneLogRecord:
    # I'm now not sure where the setting for control mode is stored, if it is in the logs at all.
    # I assume mode 2 which is the default and most common for quadcopters. It really only makes a
    # difference to the virtual joysticks in the flight replay.
    aileron, elevator, throttle, rudder = parse_stick_input(2,
                                                            record.controller_input.left_stick_x,
                                                            record.controller_input.left_stick_y,
                                                            record.controller_input.right_stick_x,
                                                            record.controller_input.right_stick_y)

    if type(record.configuration.flight_mode) is int:
        # Currently I have one log where there is an undocumented flight mode 41.
        # Probably a bug somewhere in the firmware, but handle it and its brethren gracefully.
        fm = f"unhandled_flight_mode_{record.configuration.flight_mode}"
    else:
        fm = record.configuration.flight_mode.name

    r = OpenDroneLogRecord(
        time_s=record.mission_time_ms / 1000.0,
        lat=record.drone_attitude.drone_latitude,
        lng=record.drone_attitude.drone_longitude,
        # This should be ellipsoidal height, but we're not privy to that information in the flight logs.
        alt_m=record.drone_attitude.drone_altitude,
        distance_to_home_m=record.configuration.home_info.distance_to_home_m,
        height_m=record.drone_attitude.drone_altitude,
        # ODL calculates speed as just the horizontal component.
        speed_ms=math.sqrt(record.drone_attitude.drone_x_speed ** 2 + record.drone_attitude.drone_y_speed ** 2),
        velocity_x_ms=record.drone_attitude.drone_x_speed,
        velocity_y_ms=record.drone_attitude.drone_y_speed,
        velocity_z_ms=record.drone_attitude.drone_z_speed,
        battery_percent=record.configuration.power_info.remaining_charge_pc,
        battery_voltage_v=record.configuration.power_info.voltage_mv / 1000.0,
        battery_temp_c=record.configuration.power_info.battery_temperature_deg_c,
        cell_voltages=[v / 1000.0 for v in record.configuration.power_info.cell_voltage[:record.configuration.power_info.cell_count]],
        satellites=record.configuration.satellite_count,
        rc_signal=record.configuration.controller_rssi,
        pitch_deg=math.degrees(record.drone_attitude.drone_pitch),
        roll_deg=math.degrees(record.drone_attitude.drone_roll),
        yaw_deg=math.degrees(record.drone_attitude.drone_yaw),
        gimbal_pitch_deg=record.drone_attitude.gimbal_pitch,
        gimbal_roll_deg=record.drone_attitude.gimbal_roll,
        gimbal_yaw_deg=record.drone_attitude.gimbal_yaw,
        rc_aileron=aileron,
        rc_elevator=elevator,
        rc_throttle=throttle,
        rc_rudder=rudder,
        is_photo=False,
        is_video=in_video,
        flight_mode=deslugify(fm),
        battery_full_capacity_mah=record.configuration.power_info.maximum_capacity_mah,
        battery_remained_capacity_mah=record.configuration.power_info.current_capacity_mah,
        metadata=None
    )

    return r


def main():
    if len(sys.argv) < 3:
        sys.exit(1)

    in_file = Path(sys.argv[1])
    out_file = Path(sys.argv[2])

    try:
        parse_autel_format(in_file, out_file)
        sys.exit(0)
    except Exception as e:
        print(f"Failed to parse log: {e}", file=sys.stderr)
        sys.exit(1)

#
# def main2():
#     if len(sys.argv) < 3:
#         sys.exit(1)
#
#     in_dir = Path(sys.argv[1])
#     out_dir = Path(sys.argv[2])
#
#     try:
#         for in_file in in_dir.glob("autel_*"):
#             out_file = (out_dir / in_file.stem).with_suffix(".csv")
#             parse_autel_format(in_file, out_file)
#         sys.exit(0)
#     except Exception as e:
#         print(f"Failed to parse log: {e}", file=sys.stderr)
#         sys.exit(1)
#
#
# def main3():
#     in_file = Path(sys.argv[1])
#     log = AutelDroneLog.from_file(in_file)
#     val = None
#
#     for record in log.records:
#         if record.record_type == 0:
#             if val != record.body.configuration.drone_warning_flags:
#                 val = record.body.configuration.drone_warning_flags
#                 print(f"{record.body.mission_time_ms:06} {val:b}")
#
#
if __name__ == "__main__":
    main()
