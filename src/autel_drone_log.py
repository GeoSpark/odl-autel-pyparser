# This is a generated file! Please edit source .ksy file and use kaitai-struct-compiler to rebuild
# type: ignore

import kaitaistruct
from kaitaistruct import KaitaiStruct, KaitaiStream, BytesIO
from enum import IntEnum


if getattr(kaitaistruct, 'API_VERSION', (0, 9)) < (0, 11):
    raise Exception("Incompatible Kaitai Struct Python API: 0.11 or later is required, but you have %s" % (kaitaistruct.__version__))

class AutelDroneLog(KaitaiStruct):
    """This has been mostly reverse engineered from actual logs, but also by poking around the app's source code.
    Most fields are self-explanatory and mostly make sense.
    Only log version 3 is supported, but it seems from the code that versions 1 and 2 are much the same but with fewer
    fields. It wouldn't be much work to add them if there was a need.
    There are two main types of record: full and base. Base records are odd because they are about 4 times more frequent
    than full, but often have identical latitude and longitudes as the previous full record but with a different
    timestamp. Becuase of this it causes the location of the drone to create a stair-step effect where the altitude
    varies but the horizontal position stays fixed.
    As there is less information in a base record anyway, it's probably best to just ignore them.
    """

    class EBatteryState(IntEnum):
        nominal_discharge_temperature = 0
        under_discharge_temperature = 4
        over_discharge_temperature = 8

    class EFlightMode(IntEnum):
        unknown = -1
        disarm = 0
        motor_spinning = 1
        landing = 2
        takeoff = 3
        atti_flight = 4
        gps_flight = 5
        ioc = 6
        normal_go_home = 7
        low_battery_go_home = 8
        exceed_range_go_home = 9
        rc_lost_go_home = 10
        go_home_hover = 11
        waypoint_mode = 12
        waypoint_mode_hold = 13
        mission_go_home = 14
        follow_follow = 15
        orbit_orbit = 16
        follow_hold = 17
        orbit_hold = 18
        shoot_360 = 19
        epic = 20
        rise = 21
        fade_away = 22
        into_sky = 23
        boomerang = 24
        screw = 25
        parabola = 26
        asteroid = 27
        circle_round = 28
        dolly_zoom = 29
        tripod = 30
        photographer = 31
        rectangle = 32
        rectangle_hold = 33
        polygon = 34
        polygon_hold = 35
        motion_delay = 36
        motion_delay_pause = 37
        oblique_mission = 38
        oblique_mission_pause = 39
        panoramic_mission = 40
        track_common_mode = 200
        track_parallel_mode = 201
        track_locked_mode = 202
        point_fly_inside = 203
        point_fly_outside = 204
    def __init__(self, _io, _parent=None, _root=None):
        super(AutelDroneLog, self).__init__(_io)
        self._parent = _parent
        self._root = _root or self
        self._read()

    def _read(self):
        self.magic = self._io.read_bytes(8)
        if not self.magic == b"\x41\x55\x54\x45\x4C\x5F\x46\x52":
            raise kaitaistruct.ValidationNotEqualError(b"\x41\x55\x54\x45\x4C\x5F\x46\x52", self.magic, self._io, u"/seq/0")
        self.log_version = self._io.read_u4le()
        if not self.log_version == 3:
            raise kaitaistruct.ValidationNotEqualError(3, self.log_version, self._io, u"/seq/1")
        self.header = AutelDroneLog.HeaderT(self._io, self, self._root)
        self.records = []
        i = 0
        while not self._io.is_eof():
            self.records.append(AutelDroneLog.RecordT(self._io, self, self._root))
            i += 1



    def _fetch_instances(self):
        pass
        self.header._fetch_instances()
        for i in range(len(self.records)):
            pass
            self.records[i]._fetch_instances()


    class BaseRecordT(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(AutelDroneLog.BaseRecordT, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.mission_time_ms = self._io.read_u4le()
            self.drone_attitude = AutelDroneLog.DroneAttitudeT(self._io, self, self._root)
            self.controller_input = AutelDroneLog.ControllerT(self._io, self, self._root)
            self.rc_mode = self._io.read_u1()
            self.offline_duration = self._io.read_u4le()
            self.rc_buttons = self._io.read_u1()
            self.controller_heading = self._io.read_f8le()
            self.oa_sensor = AutelDroneLog.OaSensorT(self._io, self, self._root)
            self.param1 = self._io.read_u4le()
            self.param2 = self._io.read_u4le()


        def _fetch_instances(self):
            pass
            self.drone_attitude._fetch_instances()
            self.controller_input._fetch_instances()
            self.oa_sensor._fetch_instances()


    class ConfigurationT(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(AutelDroneLog.ConfigurationT, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.flight_mode = KaitaiStream.resolve_enum(AutelDroneLog.EFlightMode, self._io.read_u1())
            self.camera_mode = self._io.read_u1()
            self.gnss_rssi = self._io.read_u1()
            self.controller_rssi = self._io.read_u1()
            self.stick_mode = self._io.read_u1()
            self.home_info = AutelDroneLog.HomeInfoT(self._io, self, self._root)
            self.distance_flown = self._io.read_f4le()
            self.drone_warning_flags = self._io.read_u4le()
            self.drone_ext_warning_flags = self._io.read_u4le()
            self.gimbal_warning_flags = self._io.read_u4le()
            self.time_remaining = self._io.read_u4le()
            self.back_time = self._io.read_u4le()
            self.satellite_count = self._io.read_u1()
            self.power_info = AutelDroneLog.PowerInfoT(self._io, self, self._root)
            self.settings = AutelDroneLog.SettingsT(self._io, self, self._root)


        def _fetch_instances(self):
            pass
            self.home_info._fetch_instances()
            self.power_info._fetch_instances()
            self.settings._fetch_instances()


    class ControllerT(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(AutelDroneLog.ControllerT, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.left_stick_x = self._io.read_u2le()
            self.left_stick_y = self._io.read_u2le()
            self.right_stick_x = self._io.read_u2le()
            self.right_stick_y = self._io.read_u2le()


        def _fetch_instances(self):
            pass


    class DroneAttitudeT(KaitaiStruct):
        """Gimbal yaw seems to be in the same frame as drone yaw, but gimbal pitch and roll are relative to the airframe.
        I think, anyway. More tests need to be done.
        """
        def __init__(self, _io, _parent=None, _root=None):
            super(AutelDroneLog.DroneAttitudeT, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.drone_latitude = self._io.read_f4le()
            self.drone_longitude = self._io.read_f4le()
            self.drone_altitude = self._io.read_f4le()
            self.drone_x_speed = self._io.read_f4le()
            self.drone_y_speed = self._io.read_f4le()
            self.drone_z_speed = self._io.read_f4le()
            self.gimbal_pitch = self._io.read_f4le()
            self.gimbal_roll = self._io.read_f4le()
            self.gimbal_yaw = self._io.read_f4le()
            self.drone_pitch = self._io.read_f4le()
            self.drone_roll = self._io.read_f4le()
            self.drone_yaw = self._io.read_f4le()


        def _fetch_instances(self):
            pass


    class FullRecordT(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(AutelDroneLog.FullRecordT, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.mission_time_ms = self._io.read_u4le()
            self.drone_attitude = AutelDroneLog.DroneAttitudeT(self._io, self, self._root)
            self.controller_input = AutelDroneLog.ControllerT(self._io, self, self._root)
            self.rc_mode = self._io.read_u1()
            self.offline_duration = self._io.read_u4le()
            self.rc_buttons = self._io.read_u1()
            self.controller_heading = self._io.read_f8le()
            self.oa_sensor = AutelDroneLog.OaSensorT(self._io, self, self._root)
            self.configuration = AutelDroneLog.ConfigurationT(self._io, self, self._root)
            self.param1 = self._io.read_u4le()
            self.param2 = self._io.read_u4le()
            self.param3 = self._io.read_u4le()
            self.param4 = self._io.read_u4le()
            self.param5 = self._io.read_u4le()


        def _fetch_instances(self):
            pass
            self.drone_attitude._fetch_instances()
            self.controller_input._fetch_instances()
            self.oa_sensor._fetch_instances()
            self.configuration._fetch_instances()


    class HeaderT(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(AutelDroneLog.HeaderT, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.header_size = self._io.read_u2le()
            self.drone_serial = (self._io.read_bytes(18)).decode(u"UTF-8")
            self.battery_serial = (self._io.read_bytes(32)).decode(u"UTF-8")
            self.location = (self._io.read_bytes(64)).decode(u"UTF-8")
            self.drone_type = self._io.read_u1()
            self.distance = self._io.read_f4le()
            self.flight_duration_s = self._io.read_u4le()
            self.max_altitude = self._io.read_f4le()
            self.video_duration = self._io.read_u4le()
            self.start_time_ms = self._io.read_u8le()
            self.timezone = self._io.read_u4le()
            self.start_latitude = self._io.read_f4le()
            self.start_longitude = self._io.read_f4le()
            self.image_count = self._io.read_u2le()
            self.video_count = self._io.read_u2le()
            self.firmware_length = self._io.read_u2le()
            self.firmware_info = (self._io.read_bytes(self.firmware_length)).decode(u"UTF-8")


        def _fetch_instances(self):
            pass


    class HomeInfoT(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(AutelDroneLog.HomeInfoT, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.home_latitude = self._io.read_f4le()
            self.home_longitude = self._io.read_f4le()
            self.distance_to_home_m = self._io.read_f4le()


        def _fetch_instances(self):
            pass


    class OaSensorT(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(AutelDroneLog.OaSensorT, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.timestamp = self._io.read_f8le()
            self.front_sensor = self._io.read_f4le()
            self.rear_sensor = self._io.read_f4le()
            self.left_sensor = self._io.read_f4le()
            self.right_sensor = self._io.read_f4le()
            self.top_sensor = self._io.read_f4le()
            self.bottom_sensor = self._io.read_f4le()


        def _fetch_instances(self):
            pass


    class PhotoRecordT(KaitaiStruct):
        """Inserted into the stream when the photo is taken.
        I think once the image is saved rather than when the button is pressed, but I could be wrong.
        """
        def __init__(self, _io, _parent=None, _root=None):
            super(AutelDroneLog.PhotoRecordT, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.file_name = (self._io.read_bytes(64)).decode(u"UTF-8")
            self.timestamp = self._io.read_u8le()
            self.latitude = self._io.read_f4le()
            self.longitude = self._io.read_f4le()


        def _fetch_instances(self):
            pass


    class PowerInfoT(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(AutelDroneLog.PowerInfoT, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.designed_volume = self._io.read_u4le()
            self.maximum_capacity_mah = self._io.read_u4le()
            self.current_capacity_mah = self._io.read_f4le()
            self.voltage_mv = self._io.read_f4le()
            self.current_draw = self._io.read_f4le()
            self.remaining_charge_pc = self._io.read_u1()
            self.battery_temperature_deg_c = self._io.read_f4le()
            self.battery_state = KaitaiStream.resolve_enum(AutelDroneLog.EBatteryState, self._io.read_u1())
            self.battery_discharge_count = self._io.read_u4le()
            self.cell_count = self._io.read_u1()
            self.cell_voltage = []
            for i in range(8):
                self.cell_voltage.append(self._io.read_f4le())



        def _fetch_instances(self):
            pass
            for i in range(len(self.cell_voltage)):
                pass



    class RecordT(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(AutelDroneLog.RecordT, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.record_type = self._io.read_u1()
            _on = self.record_type
            if _on == 0:
                pass
                self.body = AutelDroneLog.FullRecordT(self._io, self, self._root)
            elif _on == 1:
                pass
                self.body = AutelDroneLog.BaseRecordT(self._io, self, self._root)
            elif _on == 14:
                pass
                self.body = AutelDroneLog.PhotoRecordT(self._io, self, self._root)
            elif _on == 15:
                pass
                self.body = AutelDroneLog.VideoRecordT(self._io, self, self._root)


        def _fetch_instances(self):
            pass
            _on = self.record_type
            if _on == 0:
                pass
                self.body._fetch_instances()
            elif _on == 1:
                pass
                self.body._fetch_instances()
            elif _on == 14:
                pass
                self.body._fetch_instances()
            elif _on == 15:
                pass
                self.body._fetch_instances()


    class SettingsT(KaitaiStruct):
        def __init__(self, _io, _parent=None, _root=None):
            super(AutelDroneLog.SettingsT, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.oa_warning_enabled = self._io.read_u4le()
            self.oa_ext_warning_enabled = self._io.read_u4le()
            self.oa_error_code = self._io.read_u4le()
            self.max_altitude_m = self._io.read_f4le()
            self.return_to_home_altitude_m = self._io.read_f4le()
            self.beginner_mode_enabled = self._io.read_u1()
            self.low_battery_threshold_enabled = self._io.read_u1()
            self.critical_battery_threshold_enabled = self._io.read_u1()
            self.max_flight_distance_m = self._io.read_f4le()
            self.max_horizontal_speed = self._io.read_f4le()
            self.oa_enabled = self._io.read_u1()
            self.radar_enabled = self._io.read_u1()
            self.max_error = self._io.read_u4le()


        def _fetch_instances(self):
            pass


    class VideoRecordT(KaitaiStruct):
        """Inserted into the stream _when the video has finished_ BUT with a timestamp of when it was started!
        """
        def __init__(self, _io, _parent=None, _root=None):
            super(AutelDroneLog.VideoRecordT, self).__init__(_io)
            self._parent = _parent
            self._root = _root
            self._read()

        def _read(self):
            self.file_name = (self._io.read_bytes(64)).decode(u"UTF-8")
            self.timestamp = self._io.read_u8le()
            self.latitude = self._io.read_f4le()
            self.longitude = self._io.read_f4le()
            self.duration_s = self._io.read_u4le()


        def _fetch_instances(self):
            pass



