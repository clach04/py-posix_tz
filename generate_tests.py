#!/usr/bin/env python3
"""Generate test_localtime methods for test_posix_tz.py."""

import re
import sys
from posix_tz import parse_tz, mktime, localtime, iso_like_str

TIMEZONES = {
    'CST-8': 'ChinaStandardTime',
    'IST-5:30': 'IndiaStandardTime',
    'CET-1CEST,M3.5.0,M10.5.0/3:00:00': 'GermanyBerlin',
    'UTC': 'UtcTimeZone',
    'GMT0BST,M3.5.0/1:00:00,M10.5.0/2:00:00': 'UkLondon',
    'EST5EDT,M3.2.0,M11.1.0': 'UsaNewYork_TzList',
    'CST6CDT,M3.2.0,M11.1.0': 'UsaTexas',
    'PST8PDT,M3.2.0/2:00:00,M11.1.0/2:00:00': 'UsaLosAngeles_TzList',
}

TEST_FILE = 'test_posix_tz.py'


def timestamp_to_tuple(ts_str):
    ts_str = ts_str.replace('-', ' ')
    ts_str = ts_str.replace(':', ' ')
    return tuple(map(int, ts_str.split()))  # NOTE no time validation, which can and will cause odd behaviors for bad date/times

def tuple_to_varname(t):
    return 'UTC_TUPLE_%04d_%02d_%02d__%02d_%02d_%02d' % (t[0], t[1], t[2], t[3], t[4], t[5])


def tuple_to_method_suffix(t):
    return '%04d_%02d_%02d__%02d_%02d_%02d' % (t[0], t[1], t[2], t[3], t[4], t[5])


def generate_method(varname, method_suffix, ts_str, tz_string):
    parsed = parse_tz(tz_string)
    ts = mktime(timestamp_to_tuple(ts_str))
    tt = localtime(ts, parsed)
    local_str = iso_like_str(tt, parsed)
    is_dst = tt[8]
    return [
        "    def test_localtime_%s(self):" % method_suffix,
        "        ts = mktime(%s)" % varname,
        "        tt = localtime(ts, self.parsed)",
        "        assert_equal(%d, tt[8])" % is_dst,
        "        assert_equal('%s', iso_like_str(tt, self.parsed))" % local_str,
    ]


def find_class_end(lines, class_idx):
    """Find where a class body ends - either at next class, next top-level code, or EOF."""
    for i in range(class_idx + 1, len(lines)):
        line = lines[i]
        # Next class definition
        if re.match(r'^class\s+\w+', line):
            return i
        # Top-level code (not indented, not blank, not comment)
        if line.strip() and not line[0].isspace() and not line.strip().startswith('#'):
            return i
    return len(lines)


def update_test_file(ts_str):
    utc_tuple = timestamp_to_tuple(ts_str)
    varname = tuple_to_varname(utc_tuple)
    method_suffix = tuple_to_method_suffix(utc_tuple)

    with open(TEST_FILE, 'r') as f:
        lines = f.readlines()

    # Insert tuple definition after the last GMT_TUPLE line
    insert_line = None
    for i, line in enumerate(lines):
        if re.match(r'^GMT_TUPLE_\d{4}_\d{2}_\d{2}__\d{2}_\d{2}_\d{2}\s*=\s*\(', line):
            insert_line = i + 1
    if insert_line is not None:
        lines.insert(insert_line, "%s = %s\n\n" % (varname, repr(utc_tuple)))

    # Insert test methods into appropriate classes
    for tz_string, class_name in TIMEZONES.items():
        method_lines = generate_method(varname, method_suffix, ts_str, tz_string)
        method_text = '\n'.join(method_lines) + '\n'

        # Find this class
        class_idx = None
        for i, line in enumerate(lines):
            if re.match(r'^class\s+' + re.escape(class_name) + r'\s*\(', line):
                class_idx = i
                break

        if class_idx is not None:
            class_end = find_class_end(lines, class_idx)
            # Insert before the last blank line(s) at end of class
            insert_idx = class_end
            while insert_idx > class_idx + 1 and lines[insert_idx - 1].strip() == '':
                insert_idx -= 1
            lines.insert(insert_idx, '\n')
            lines.insert(insert_idx + 1, method_text)

    with open(TEST_FILE, 'w') as f:
        f.writelines(lines)

    print("Updated %s" % TEST_FILE)


if __name__ == '__main__':
    ts = sys.argv[1] if len(sys.argv) > 1 else '2026-06-28 19:44:14'
    update_test_file(ts)
