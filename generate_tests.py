#!/usr/bin/env python3
"""Generate test_localtime methods for test_posix_tz.py."""

from posix_tz import parse_tz, mktime, localtime, iso_like_str

TIMEZONES = {
    'CST-8': 'ChinaStandardTime',
    'IST-5:30': 'IndiaStandardTime',
    'CET-1CEST,M3.5.0,M10.5.0/3:00:00': 'GermanyBerlin',
    'UTC': 'UtcTimeZone',
    'GMT0BST,M3.5.0/1:00:00,M10.5.0/1:00:00': 'UkLondon',
    'EST5EDT,M3.2.0,M11.1.0': 'UsaNewYork_TzList',
    'CST6CDT,M3.2.0,M11.1.0': 'UsaTexas',
    'PST8PDT,M3.2.0/2:00:00,M11.1.0/2:00:00': 'UsaLosAngeles_TzList',
}


def timestamp_to_tuple(ts_str):
    """Convert 'YYYY-MM-DD HH:MM:SS' to UTC tuple."""
    ts_str = ts_str.replace('-', ' ')
    ts_str = ts_str.replace(':', ' ')
    return tuple(map(int, ts_str.split()))  # NOTE no time validation, which can and will cause odd behaviors for bad date/times


def tuple_to_varname(t):
    """Convert tuple to UTC_TUPLE_YYYY_MM_DD__HH_MM_SS."""
    return 'UTC_TUPLE_%04d_%02d_%02d__%02d_%02d_%02d' % (t[0], t[1], t[2], t[3], t[4], t[5])

def tuple_to_testname(t):
    """Convert tuple to test_localtime_YYYY_MM_DD__HH_MM_SS."""
    return 'test_localtime_%04d_%02d_%02d__%02d_%02d_%02d' % (t[0], t[1], t[2], t[3], t[4], t[5])


def generate(ts_str):
    utc_tuple = timestamp_to_tuple(ts_str)
    print('utc_tuple = ', utc_tuple)
    varname = tuple_to_varname(utc_tuple)
    method_name = tuple_to_testname(utc_tuple)

    lines = [f"{varname} = {repr(utc_tuple)}", '']

    for tz_string, class_name in TIMEZONES.items():
        parsed = parse_tz(tz_string)
        ts = mktime(utc_tuple)
        tt = localtime(ts, parsed)
        local_str = iso_like_str(tt, parsed)
        is_dst = tt[8]

        lines.append(f"# {class_name}")
        lines.append(f"    def {method_name}(self):")
        lines.append(f"        ts = mktime({varname})")
        lines.append(f"        tt = localtime(ts, self.parsed)")
        lines.append(f"        assert_equal({is_dst}, tt[8])")
        lines.append(f"        assert_equal('{local_str}', iso_like_str(tt, self.parsed))")
        lines.append('')

    return '\n'.join(lines)


if __name__ == '__main__':
    import sys
    ts = sys.argv[1] if len(sys.argv) > 1 else '2026-06-28 19:44:14'
    print('# ' + ts)
    print(generate(ts))
    print('# For now, need to manually copy/paste to the correct place')
