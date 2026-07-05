# test_posix_tz does **not** use unittest, as it's not included by default with MicroPython
# not a robust test suite, stops on errors (and under MicroPython, stops with very little context

import time

from posix_tz import localtime, mktime  # NOTE overrides compared with CPython time stdlib
from posix_tz import determine_change, parse_tz, iso_like_str

DEFAULT_FATAL = True
DEFAULT_FATAL = False  # Debug!
is_mp = False

failure_count = 0

def assert_equal(a, b, fatal=DEFAULT_FATAL):
    try:
        assert a == b, '%r != %r' % (a, b)
    except AssertionError as info:
        global failure_count
        failure_count += 1
        if fatal:
            raise
        else:
            # TODO
            print('AssertionError! Carrying on to next test: %r' % (info,))

def assert_equal_timetuple(a, b, fatal=DEFAULT_FATAL):
    """For testing purposes make CPython struct a tuple, and restrict to 8 items (ignoreing 9th)
    TODO revisiting item throwing away
    """
    tuple_a = (a[0], a[1], a[2], a[3], a[4], a[5], a[6], a[7])
    tuple_b = (b[0], b[1], b[2], b[3], b[4], b[5], b[6], b[7])
    assert_equal(tuple_a, tuple_b, fatal=fatal)

def assert_is_none(a):
    assert a is None, '%r != %r' % (a, None)

class MyBaseTestCase:
    def run(self):
        print('Running tests %r:' % self.__class__.__name__)
        tests = []
        for x in dir(self):
            if x.startswith('test'):
                tests.append(x)
        tests.sort()
        for test in tests:
            func = getattr(self, test)
            print('Running test %s.%s' % (self.__class__.__name__, test))
            func()

class MyTestCase(MyBaseTestCase):
    def test1(self):
        assert_equal(0, 0)
        assert_equal(0, 1)

class UtcOffsets(MyBaseTestCase):
    def __init__(self):
        self.parsed = parse_tz('UTC')

    def test_name(self):
        assert_equal('UTC', self.parsed.name)

    def test_offset(self):
        assert_equal(0, self.parsed.offset)

    def test_dstoffset(self):
        assert_is_none(self.parsed.dst_offset)  # TODO revisit this

    def test_dst_name(self):
        assert_equal('', self.parsed.dst_name)

class GmtOffsets(MyBaseTestCase):
    def __init__(self):
        self.parsed = parse_tz('GMT')

    def test_name(self):
        assert_equal('GMT', self.parsed.name)

    def test_offset(self):
        assert_equal(0, self.parsed.offset)

    def test_dstoffset(self):
        assert_is_none(self.parsed.dst_offset)  # TODO revisit this

    def test_dst_name(self):
        assert_equal('', self.parsed.dst_name)

class GmtZeroOffsets(MyBaseTestCase):
    def __init__(self):
        self.parsed = parse_tz('GMT0')

    def test_name(self):
        assert_equal('GMT', self.parsed.name)

    def test_offset(self):
        assert_equal(0, self.parsed.offset)

    def test_dstoffset(self):
        assert_is_none(self.parsed.dst_offset)  # TODO revisit this

    def test_dst_name(self):
        assert_equal('', self.parsed.dst_name)

class GmtMinusZeroOffsets(MyBaseTestCase):
    def __init__(self):
        self.parsed = parse_tz('GMT-0')

    def test_name(self):
        assert_equal('GMT', self.parsed.name)

    def test_offset(self):
        assert_equal(0, self.parsed.offset)

    def test_dstoffset(self):
        assert_is_none(self.parsed.dst_offset)  # TODO revisit this

    def test_dst_name(self):
        assert_equal('', self.parsed.dst_name)

class GmtPlusZeroOffsets(MyBaseTestCase):
    def __init__(self):
        self.parsed = parse_tz('GMT+0')

    def test_name(self):
        assert_equal('GMT', self.parsed.name)

    def test_offset(self):
        assert_equal(0, self.parsed.offset)

    def test_dstoffset(self):
        assert_is_none(self.parsed.dst_offset)  # TODO revisit this

    def test_dst_name(self):
        assert_equal('', self.parsed.dst_name)

class IndiaOffsets(MyBaseTestCase):
    def __init__(self):
        self.parsed = parse_tz('IST-5:30')

    def test_name(self):
        assert_equal('IST', self.parsed.name)

    def test_offset(self):
        assert_equal(19800, self.parsed.offset)

    def test_dstoffset(self):
        assert_is_none(self.parsed.dst_offset)  # TODO revisit this

    def test_dst_name(self):
        assert_equal('', self.parsed.dst_name)

class UsaLosAngeles(MyBaseTestCase):
    def __init__(self):
        self.parsed = parse_tz('PST8PDT,M3.2.0,M11.1.0')

    def test_name(self):
        assert_equal('PST', self.parsed.name)

    def test_offset(self):
        assert_equal(-8 * 60 * 60, self.parsed.offset)

    def test_dstoffset(self):
        assert_equal(-7 * 60 * 60, self.parsed.dst_offset)

    def test_dst_name(self):
        assert_equal('PDT', self.parsed.dst_name)

    def test_2025(self):
        start_date = time.gmtime(determine_change(self.parsed.start, 2025, self.parsed.offset))
        end_date = time.gmtime(determine_change(self.parsed.end, 2025, self.parsed.dst_offset))
        canon_start_date = (2025, 3, 9, 10, 0, 0, 6, 68)
        canon_end_date = (2025, 11, 2, 9, 0, 0, 6, 306)
        assert_equal_timetuple(canon_end_date, end_date)
        assert_equal_timetuple(canon_start_date, start_date)

class UsaLosAngeles_2am(UsaLosAngeles):
    def __init__(self):
        self.parsed = parse_tz('PST8PDT,M3.2.0/2:00:00,M11.1.0/2:00:00')

class UsaNewYork(MyBaseTestCase):
    def __init__(self):
        self.parsed = parse_tz('EST5EDT,M3.2.0,M11.1.0')

    def test_name(self):
        assert_equal('EST', self.parsed.name)

    def test_offset(self):
        assert_equal(-5 * 60 * 60, self.parsed.offset)

    def test_dstoffset(self):
        assert_equal(-4 * 60 * 60, self.parsed.dst_offset)

    def test_dst_name(self):
        assert_equal('EDT', self.parsed.dst_name)

    def test_2025(self):
        start_date = time.gmtime(determine_change(self.parsed.start, 2025, self.parsed.offset))
        end_date = time.gmtime(determine_change(self.parsed.end, 2025, self.parsed.dst_offset))
        canon_start_date = (2025, 3, 9, 7, 0, 0, 6, 68)
        canon_end_date = (2025, 11, 2, 6, 0, 0, 6, 306)
        assert_equal_timetuple(canon_end_date, end_date)
        assert_equal_timetuple(canon_start_date, start_date)

class UsaNewYork_2am(UsaNewYork):
    def __init__(self):
        self.parsed = parse_tz('EST5EDT,M3.2.0/2:00:00,M11.1.0/2:00:00')

class UsaLosAngeles_2am_end_only(UsaLosAngeles):
    def __init__(self):
        self.parsed = parse_tz('PST8PDT,M3.2.0,M11.1.0/2:00:00')


GMT_TUPLE_2026_06_28__19_44_14 = (2026, 6, 28, 19, 44, 14, 6, 179, 0)
GMT_TUPLE_2025_01_01__00_00_00 = (2025, 1, 1, 0, 0, 0, 2, 1, 0)


# 2026 Interesting Los Angeles winter to DST transition period
UTC_TUPLE_2026_03_08__09_00_00 = (2026, 3, 8, 9, 0, 0)
UTC_TUPLE_2026_03_08__09_59_59 = (2026, 3, 8, 9, 59, 59)
UTC_TUPLE_2026_03_08__10_00_00 = (2026, 3, 8, 10, 0, 0)
UTC_TUPLE_2026_03_08__11_00_00 = (2026, 3, 8, 11, 0, 0)

# 2026 Interesting London winter to DST transition period
UTC_TUPLE_2026_03_29__04_00_00 = (2026, 3, 29, 4, 0, 0)
UTC_TUPLE_2026_03_29__03_00_00 = (2026, 3, 29, 3, 0, 0)
UTC_TUPLE_2026_03_29__02_59_59 = (2026, 3, 29, 2, 59, 59)
UTC_TUPLE_2026_03_29__02_00_00 = (2026, 3, 29, 2, 0, 0)
UTC_TUPLE_2026_03_29__01_59_59 = (2026, 3, 29, 1, 59, 59)
UTC_TUPLE_2026_03_29__01_00_00 = (2026, 3, 29, 1, 0, 0)
UTC_TUPLE_2026_03_29__00_59_59 = (2026, 3, 29, 0, 59, 59)
UTC_TUPLE_2026_03_29__00_00_00 = (2026, 3, 29, 0, 0, 0)

# 2026 Interesting London DST over transition period
UTC_TUPLE_2026_10_25__02_00_00 = (2026, 10, 25, 2, 0, 0)
UTC_TUPLE_2026_10_25__01_00_00 = (2026, 10, 25, 1, 0, 0)
UTC_TUPLE_2026_10_25__00_00_00 = (2026, 10, 25, 0, 0, 0)
UTC_TUPLE_2026_10_24__23_59_59 = (2026, 10, 24, 23, 59, 59)
UTC_TUPLE_2026_10_24__23_00_00 = (2026, 10, 24, 23, 0, 0)
UTC_TUPLE_2026_10_24__22_59_59 = (2026, 10, 24, 22, 59, 59)
UTC_TUPLE_2026_11_01__08_30_00 = (2026, 11, 1, 8, 30, 0, 6, 305, 0)


UTC_TUPLE_2026_07_05__06_09_00 = (2026,  7, 5, 6, 9, 0)
UTC_TUPLE_2026_11_01__06_09_00 = (2026, 11, 1, 6, 9, 0)

# 2026 Interesting Los Angeles DST over transition period
UTC_TUPLE_2026_11_01__07_00_00 = (2026, 11, 1, 7, 0, 0)
UTC_TUPLE_2026_11_01__08_00_00 = (2026, 11, 1, 8, 0, 0)
UTC_TUPLE_2026_11_01__08_59_59 = (2026, 11, 1, 8, 59, 59)
UTC_TUPLE_2026_11_01__09_00_00 = (2026, 11, 1, 9, 0, 0)
UTC_TUPLE_2026_11_01__10_00_00 = (2026, 11, 1, 10, 0, 0)

class ChinaStandardTime(MyBaseTestCase):
    def __init__(self):
        self.parsed = parse_tz('CST-8')

    def test_name(self):
        assert_equal('CST', self.parsed.name)

    def test_offset(self):
        assert_equal(8 * 60 * 60, self.parsed.offset)

    def test_dstoffset(self):
        assert_is_none(self.parsed.dst_offset)

    def test_dst_name(self):
        assert_equal('', self.parsed.dst_name)

    def test_localtime(self):
        ts = mktime(GMT_TUPLE_2026_06_28__19_44_14)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-06-29 03:44:14 CST', iso_like_str(tt, self.parsed))

    def test_localtime_jan2025(self):
        ts = mktime(GMT_TUPLE_2025_01_01__00_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2025-01-01 08:00:00 CST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_11_01__08_30_00(self):
        ts = mktime(UTC_TUPLE_2026_11_01__08_30_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-11-01 16:30:00 CST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_10_24__22_59_59(self):
        ts = mktime(UTC_TUPLE_2026_10_24__22_59_59)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-10-25 06:59:59 CST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_10_24__23_00_00(self):
        ts = mktime(UTC_TUPLE_2026_10_24__23_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-10-25 07:00:00 CST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_10_24__23_59_59(self):
        ts = mktime(UTC_TUPLE_2026_10_24__23_59_59)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-10-25 07:59:59 CST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_10_25__00_00_00(self):
        ts = mktime(UTC_TUPLE_2026_10_25__00_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-10-25 08:00:00 CST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_10_25__01_00_00(self):
        ts = mktime(UTC_TUPLE_2026_10_25__01_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-10-25 09:00:00 CST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_10_25__02_00_00(self):
        ts = mktime(UTC_TUPLE_2026_10_25__02_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-10-25 10:00:00 CST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__00_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_29__00_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-03-29 08:00:00 CST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__00_59_59(self):
        ts = mktime(UTC_TUPLE_2026_03_29__00_59_59)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-03-29 08:59:59 CST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__01_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_29__01_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-03-29 09:00:00 CST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__01_59_59(self):
        ts = mktime(UTC_TUPLE_2026_03_29__01_59_59)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-03-29 09:59:59 CST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__02_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_29__02_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-03-29 10:00:00 CST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__02_59_59(self):
        ts = mktime(UTC_TUPLE_2026_03_29__02_59_59)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-03-29 10:59:59 CST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__03_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_29__03_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-03-29 11:00:00 CST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__04_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_29__04_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-03-29 12:00:00 CST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_08__09_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_08__09_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-03-08 17:00:00 CST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_08__09_59_59(self):
        ts = mktime(UTC_TUPLE_2026_03_08__09_59_59)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-03-08 17:59:59 CST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_08__10_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_08__10_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-03-08 18:00:00 CST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_08__11_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_08__11_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-03-08 19:00:00 CST', iso_like_str(tt, self.parsed))

class IndiaStandardTime(MyBaseTestCase):
    def __init__(self):
        self.parsed = parse_tz('IST-5:30')

    def test_name(self):
        assert_equal('IST', self.parsed.name)

    def test_offset(self):
        assert_equal(19800, self.parsed.offset)

    def test_dstoffset(self):
        assert_is_none(self.parsed.dst_offset)

    def test_dst_name(self):
        assert_equal('', self.parsed.dst_name)

    def test_localtime(self):
        ts = mktime(GMT_TUPLE_2026_06_28__19_44_14)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-06-29 01:14:14 IST', iso_like_str(tt, self.parsed))

    def test_localtime_jan2025(self):
        ts = mktime(GMT_TUPLE_2025_01_01__00_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2025-01-01 05:30:00 IST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_11_01__08_30_00(self):
        ts = mktime(UTC_TUPLE_2026_11_01__08_30_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-11-01 14:00:00 IST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_10_24__22_59_59(self):
        ts = mktime(UTC_TUPLE_2026_10_24__22_59_59)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-10-25 04:29:59 IST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_10_24__23_00_00(self):
        ts = mktime(UTC_TUPLE_2026_10_24__23_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-10-25 04:30:00 IST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_10_24__23_59_59(self):
        ts = mktime(UTC_TUPLE_2026_10_24__23_59_59)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-10-25 05:29:59 IST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_10_25__00_00_00(self):
        ts = mktime(UTC_TUPLE_2026_10_25__00_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-10-25 05:30:00 IST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_10_25__01_00_00(self):
        ts = mktime(UTC_TUPLE_2026_10_25__01_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-10-25 06:30:00 IST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_10_25__02_00_00(self):
        ts = mktime(UTC_TUPLE_2026_10_25__02_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-10-25 07:30:00 IST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__00_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_29__00_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-03-29 05:30:00 IST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__00_59_59(self):
        ts = mktime(UTC_TUPLE_2026_03_29__00_59_59)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-03-29 06:29:59 IST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__01_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_29__01_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-03-29 06:30:00 IST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__01_59_59(self):
        ts = mktime(UTC_TUPLE_2026_03_29__01_59_59)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-03-29 07:29:59 IST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__02_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_29__02_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-03-29 07:30:00 IST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__02_59_59(self):
        ts = mktime(UTC_TUPLE_2026_03_29__02_59_59)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-03-29 08:29:59 IST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__03_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_29__03_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-03-29 08:30:00 IST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__04_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_29__04_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-03-29 09:30:00 IST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_08__09_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_08__09_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-03-08 14:30:00 IST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_08__09_59_59(self):
        ts = mktime(UTC_TUPLE_2026_03_08__09_59_59)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-03-08 15:29:59 IST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_08__10_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_08__10_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-03-08 15:30:00 IST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_08__11_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_08__11_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-03-08 16:30:00 IST', iso_like_str(tt, self.parsed))

class GermanyBerlin(MyBaseTestCase):
    def __init__(self):
        self.parsed = parse_tz('CET-1CEST,M3.5.0,M10.5.0/3:00:00')

    def test_name(self):
        assert_equal('CET', self.parsed.name)

    def test_offset(self):
        assert_equal(1 * 60 * 60, self.parsed.offset)

    def test_dstoffset(self):
        assert_equal(2 * 60 * 60, self.parsed.dst_offset)

    def test_dst_name(self):
        assert_equal('CEST', self.parsed.dst_name)

    def test_localtime(self):
        ts = mktime(GMT_TUPLE_2026_06_28__19_44_14)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-06-28 21:44:14 CEST', iso_like_str(tt, self.parsed))

    def test_localtime_jan2025(self):
        ts = mktime(GMT_TUPLE_2025_01_01__00_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2025-01-01 01:00:00 CET', iso_like_str(tt, self.parsed))

    def test_localtime_2026_11_01__08_30_00(self):
        ts = mktime(UTC_TUPLE_2026_11_01__08_30_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-11-01 09:30:00 CET', iso_like_str(tt, self.parsed))

    def test_localtime_2026_10_24__22_59_59(self):
        ts = mktime(UTC_TUPLE_2026_10_24__22_59_59)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-10-25 00:59:59 CEST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_10_24__23_00_00(self):
        ts = mktime(UTC_TUPLE_2026_10_24__23_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-10-25 01:00:00 CEST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_10_24__23_59_59(self):
        ts = mktime(UTC_TUPLE_2026_10_24__23_59_59)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-10-25 01:59:59 CEST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_10_25__00_00_00(self):
        ts = mktime(UTC_TUPLE_2026_10_25__00_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-10-25 02:00:00 CEST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_10_25__01_00_00(self):
        ts = mktime(UTC_TUPLE_2026_10_25__01_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-10-25 02:00:00 CET', iso_like_str(tt, self.parsed))

    def test_localtime_2026_10_25__02_00_00(self):
        ts = mktime(UTC_TUPLE_2026_10_25__02_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-10-25 03:00:00 CET', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__00_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_29__00_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-03-29 01:00:00 CET', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__00_59_59(self):
        ts = mktime(UTC_TUPLE_2026_03_29__00_59_59)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-03-29 01:59:59 CET', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__01_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_29__01_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-03-29 03:00:00 CEST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__01_59_59(self):
        ts = mktime(UTC_TUPLE_2026_03_29__01_59_59)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-03-29 03:59:59 CEST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__02_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_29__02_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-03-29 04:00:00 CEST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__02_59_59(self):
        ts = mktime(UTC_TUPLE_2026_03_29__02_59_59)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-03-29 04:59:59 CEST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__03_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_29__03_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-03-29 05:00:00 CEST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__04_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_29__04_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-03-29 06:00:00 CEST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_08__09_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_08__09_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-03-08 10:00:00 CET', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_08__09_59_59(self):
        ts = mktime(UTC_TUPLE_2026_03_08__09_59_59)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-03-08 10:59:59 CET', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_08__10_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_08__10_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-03-08 11:00:00 CET', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_08__11_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_08__11_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-03-08 12:00:00 CET', iso_like_str(tt, self.parsed))

class GermanyBerlin_NoMins(MyBaseTestCase):
    def __init__(self):
        self.parsed = parse_tz('CET-1CEST,M3.5.0,M10.5.0/3')


class UtcTimeZone(MyBaseTestCase):
    def __init__(self):
        self.parsed = parse_tz('UTC')

    def test_name(self):
        assert_equal('UTC', self.parsed.name)

    def test_offset(self):
        assert_equal(0, self.parsed.offset)

    def test_dstoffset(self):
        assert_is_none(self.parsed.dst_offset)

    def test_dst_name(self):
        assert_equal('', self.parsed.dst_name)

    def test_localtime(self):
        ts = mktime(GMT_TUPLE_2026_06_28__19_44_14)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-06-28 19:44:14 UTC', iso_like_str(tt, self.parsed))

    def test_localtime_jan2025(self):
        ts = mktime(GMT_TUPLE_2025_01_01__00_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2025-01-01 00:00:00 UTC', iso_like_str(tt, self.parsed))

    def test_localtime_2026_11_01__08_30_00(self):
        ts = mktime(UTC_TUPLE_2026_11_01__08_30_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-11-01 08:30:00 UTC', iso_like_str(tt, self.parsed))

    def test_localtime_2026_10_24__22_59_59(self):
        ts = mktime(UTC_TUPLE_2026_10_24__22_59_59)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-10-24 22:59:59 UTC', iso_like_str(tt, self.parsed))

    def test_localtime_2026_10_24__23_00_00(self):
        ts = mktime(UTC_TUPLE_2026_10_24__23_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-10-24 23:00:00 UTC', iso_like_str(tt, self.parsed))

    def test_localtime_2026_10_24__23_59_59(self):
        ts = mktime(UTC_TUPLE_2026_10_24__23_59_59)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-10-24 23:59:59 UTC', iso_like_str(tt, self.parsed))

    def test_localtime_2026_10_25__00_00_00(self):
        ts = mktime(UTC_TUPLE_2026_10_25__00_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-10-25 00:00:00 UTC', iso_like_str(tt, self.parsed))

    def test_localtime_2026_10_25__01_00_00(self):
        ts = mktime(UTC_TUPLE_2026_10_25__01_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-10-25 01:00:00 UTC', iso_like_str(tt, self.parsed))

    def test_localtime_2026_10_25__02_00_00(self):
        ts = mktime(UTC_TUPLE_2026_10_25__02_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-10-25 02:00:00 UTC', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__00_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_29__00_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-03-29 00:00:00 UTC', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__00_59_59(self):
        ts = mktime(UTC_TUPLE_2026_03_29__00_59_59)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-03-29 00:59:59 UTC', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__01_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_29__01_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-03-29 01:00:00 UTC', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__01_59_59(self):
        ts = mktime(UTC_TUPLE_2026_03_29__01_59_59)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-03-29 01:59:59 UTC', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__02_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_29__02_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-03-29 02:00:00 UTC', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__02_59_59(self):
        ts = mktime(UTC_TUPLE_2026_03_29__02_59_59)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-03-29 02:59:59 UTC', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__03_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_29__03_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-03-29 03:00:00 UTC', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__04_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_29__04_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-03-29 04:00:00 UTC', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_08__09_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_08__09_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-03-08 09:00:00 UTC', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_08__09_59_59(self):
        ts = mktime(UTC_TUPLE_2026_03_08__09_59_59)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-03-08 09:59:59 UTC', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_08__10_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_08__10_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-03-08 10:00:00 UTC', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_08__11_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_08__11_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-03-08 11:00:00 UTC', iso_like_str(tt, self.parsed))

class UkLondon(MyBaseTestCase):
    def __init__(self):
        # from https://www.gov.uk/when-do-the-clocks-change
        """
            In the UK the clocks go forward 1 hour at 1am on the last Sunday in March,
            and back 1 hour at 2am on the last Sunday in October.

            The period when the clocks are 1 hour ahead is called British Summer Time (BST).
            There's more daylight in the evenings and less in the mornings (sometimes called Daylight Saving Time).

            When the clocks go back, the UK is on Greenwich Mean Time (GMT).
        """
        self.parsed = parse_tz('GMT0BST,M3.5.0/1:00:00,M10.5.0/2:00:00')

    def test_name(self):
        assert_equal('GMT', self.parsed.name)

    def test_offset(self):
        assert_equal(0, self.parsed.offset)

    def test_dstoffset(self):
        assert_equal(1 * 60 * 60, self.parsed.dst_offset)

    def test_dst_name(self):
        assert_equal('BST', self.parsed.dst_name)

    def test_localtime(self):
        ts = mktime(GMT_TUPLE_2026_06_28__19_44_14)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-06-28 20:44:14 BST', iso_like_str(tt, self.parsed))

    def test_localtime_jan2025(self):
        ts = mktime(GMT_TUPLE_2025_01_01__00_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2025-01-01 00:00:00 GMT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_11_01__08_30_00(self):
        ts = mktime(UTC_TUPLE_2026_11_01__08_30_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-11-01 08:30:00 GMT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_10_24__22_59_59(self):
        ts = mktime(UTC_TUPLE_2026_10_24__22_59_59)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-10-24 23:59:59 BST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_10_24__23_00_00(self):
        ts = mktime(UTC_TUPLE_2026_10_24__23_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-10-25 00:00:00 BST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_10_24__23_59_59(self):
        ts = mktime(UTC_TUPLE_2026_10_24__23_59_59)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-10-25 00:59:59 BST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_10_25__00_00_00(self):
        ts = mktime(UTC_TUPLE_2026_10_25__00_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-10-25 01:00:00 BST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_10_25__01_00_00(self):
        ts = mktime(UTC_TUPLE_2026_10_25__01_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-10-25 01:00:00 GMT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_10_25__02_00_00(self):
        ts = mktime(UTC_TUPLE_2026_10_25__02_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-10-25 02:00:00 GMT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__00_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_29__00_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-03-29 00:00:00 GMT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__00_59_59(self):
        ts = mktime(UTC_TUPLE_2026_03_29__00_59_59)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-03-29 00:59:59 GMT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__01_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_29__01_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-03-29 02:00:00 BST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__01_59_59(self):
        ts = mktime(UTC_TUPLE_2026_03_29__01_59_59)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-03-29 02:59:59 BST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__02_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_29__02_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-03-29 03:00:00 BST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__02_59_59(self):
        ts = mktime(UTC_TUPLE_2026_03_29__02_59_59)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-03-29 03:59:59 BST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__03_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_29__03_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-03-29 04:00:00 BST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__04_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_29__04_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-03-29 05:00:00 BST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_08__09_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_08__09_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-03-08 09:00:00 GMT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_08__09_59_59(self):
        ts = mktime(UTC_TUPLE_2026_03_08__09_59_59)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-03-08 09:59:59 GMT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_08__10_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_08__10_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-03-08 10:00:00 GMT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_08__11_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_08__11_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-03-08 11:00:00 GMT', iso_like_str(tt, self.parsed))

class UkLondon_NoMins(MyBaseTestCase):
    def __init__(self):
        self.parsed = parse_tz('GMT0BST,M3.5.0/1,M10.5.0/2')  # see UkLondon


class UsaNewYork_TzList(MyBaseTestCase):
    def __init__(self):
        self.parsed = parse_tz('EST5EDT,M3.2.0,M11.1.0')

    def test_name(self):
        assert_equal('EST', self.parsed.name)

    def test_offset(self):
        assert_equal(-5 * 60 * 60, self.parsed.offset)

    def test_dstoffset(self):
        assert_equal(-4 * 60 * 60, self.parsed.dst_offset)

    def test_dst_name(self):
        assert_equal('EDT', self.parsed.dst_name)

    def test_localtime(self):
        ts = mktime(GMT_TUPLE_2026_06_28__19_44_14)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-06-28 15:44:14 EDT', iso_like_str(tt, self.parsed))

    def test_localtime_jan2025(self):
        ts = mktime(GMT_TUPLE_2025_01_01__00_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2024-12-31 19:00:00 EST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_11_01__08_30_00(self):
        ts = mktime(UTC_TUPLE_2026_11_01__08_30_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-11-01 03:30:00 EST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_10_24__22_59_59(self):
        ts = mktime(UTC_TUPLE_2026_10_24__22_59_59)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-10-24 18:59:59 EDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_10_24__23_00_00(self):
        ts = mktime(UTC_TUPLE_2026_10_24__23_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-10-24 19:00:00 EDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_10_24__23_59_59(self):
        ts = mktime(UTC_TUPLE_2026_10_24__23_59_59)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-10-24 19:59:59 EDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_10_25__00_00_00(self):
        ts = mktime(UTC_TUPLE_2026_10_25__00_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-10-24 20:00:00 EDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_10_25__01_00_00(self):
        ts = mktime(UTC_TUPLE_2026_10_25__01_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-10-24 21:00:00 EDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_10_25__02_00_00(self):
        ts = mktime(UTC_TUPLE_2026_10_25__02_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-10-24 22:00:00 EDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__00_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_29__00_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-03-28 20:00:00 EDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__00_59_59(self):
        ts = mktime(UTC_TUPLE_2026_03_29__00_59_59)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-03-28 20:59:59 EDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__01_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_29__01_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-03-28 21:00:00 EDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__01_59_59(self):
        ts = mktime(UTC_TUPLE_2026_03_29__01_59_59)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-03-28 21:59:59 EDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__02_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_29__02_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-03-28 22:00:00 EDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__02_59_59(self):
        ts = mktime(UTC_TUPLE_2026_03_29__02_59_59)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-03-28 22:59:59 EDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__03_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_29__03_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-03-28 23:00:00 EDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__04_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_29__04_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-03-29 00:00:00 EDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_08__09_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_08__09_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-03-08 05:00:00 EDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_08__09_59_59(self):
        ts = mktime(UTC_TUPLE_2026_03_08__09_59_59)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-03-08 05:59:59 EDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_08__10_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_08__10_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-03-08 06:00:00 EDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_08__11_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_08__11_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-03-08 07:00:00 EDT', iso_like_str(tt, self.parsed))

class UsaTexas(MyBaseTestCase):
    def __init__(self):
        self.parsed = parse_tz('CST6CDT,M3.2.0,M11.1.0')

    def test_name(self):
        assert_equal('CST', self.parsed.name)

    def test_offset(self):
        assert_equal(-6 * 60 * 60, self.parsed.offset)

    def test_dstoffset(self):
        assert_equal(-5 * 60 * 60, self.parsed.dst_offset)

    def test_dst_name(self):
        assert_equal('CDT', self.parsed.dst_name)

    def test_localtime(self):
        ts = mktime(GMT_TUPLE_2026_06_28__19_44_14)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-06-28 14:44:14 CDT', iso_like_str(tt, self.parsed))

    def test_localtime_jan2025(self):
        ts = mktime(GMT_TUPLE_2025_01_01__00_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2024-12-31 18:00:00 CST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_11_01__08_30_00(self):
        ts = mktime(UTC_TUPLE_2026_11_01__08_30_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-11-01 02:30:00 CST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_10_24__22_59_59(self):
        ts = mktime(UTC_TUPLE_2026_10_24__22_59_59)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-10-24 17:59:59 CDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_10_24__23_00_00(self):
        ts = mktime(UTC_TUPLE_2026_10_24__23_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-10-24 18:00:00 CDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_10_24__23_59_59(self):
        ts = mktime(UTC_TUPLE_2026_10_24__23_59_59)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-10-24 18:59:59 CDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_10_25__00_00_00(self):
        ts = mktime(UTC_TUPLE_2026_10_25__00_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-10-24 19:00:00 CDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_10_25__01_00_00(self):
        ts = mktime(UTC_TUPLE_2026_10_25__01_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-10-24 20:00:00 CDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_10_25__02_00_00(self):
        ts = mktime(UTC_TUPLE_2026_10_25__02_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-10-24 21:00:00 CDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__00_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_29__00_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-03-28 19:00:00 CDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__00_59_59(self):
        ts = mktime(UTC_TUPLE_2026_03_29__00_59_59)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-03-28 19:59:59 CDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__01_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_29__01_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-03-28 20:00:00 CDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__01_59_59(self):
        ts = mktime(UTC_TUPLE_2026_03_29__01_59_59)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-03-28 20:59:59 CDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__02_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_29__02_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-03-28 21:00:00 CDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__02_59_59(self):
        ts = mktime(UTC_TUPLE_2026_03_29__02_59_59)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-03-28 21:59:59 CDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__03_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_29__03_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-03-28 22:00:00 CDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__04_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_29__04_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-03-28 23:00:00 CDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_08__09_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_08__09_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-03-08 04:00:00 CDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_08__09_59_59(self):
        ts = mktime(UTC_TUPLE_2026_03_08__09_59_59)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-03-08 04:59:59 CDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_08__10_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_08__10_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-03-08 05:00:00 CDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_08__11_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_08__11_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-03-08 06:00:00 CDT', iso_like_str(tt, self.parsed))

class UsaLosAngeles_TzList(MyBaseTestCase):
    def __init__(self):
        self.parsed = parse_tz('PST8PDT,M3.2.0/2:00:00,M11.1.0/2:00:00')

    def test_name(self):
        assert_equal('PST', self.parsed.name)

    def test_offset(self):
        assert_equal(-8 * 60 * 60, self.parsed.offset)

    def test_dstoffset(self):
        assert_equal(-7 * 60 * 60, self.parsed.dst_offset)

    def test_dst_name(self):
        assert_equal('PDT', self.parsed.dst_name)

    def test_localtime(self):
        ts = mktime(GMT_TUPLE_2026_06_28__19_44_14)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-06-28 12:44:14 PDT', iso_like_str(tt, self.parsed))

    def test_localtime_jan2025(self):
        ts = mktime(GMT_TUPLE_2025_01_01__00_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2024-12-31 16:00:00 PST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_07_05__06_09_00(self):
        ts = mktime(UTC_TUPLE_2026_07_05__06_09_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-07-04 23:09:00 PDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_11_01__06_09_00(self):
        ts = mktime(UTC_TUPLE_2026_11_01__06_09_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-10-31 23:09:00 PDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_11_01__07_00_00(self):
        ts = mktime(UTC_TUPLE_2026_11_01__07_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-11-01 00:00:00 PDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_11_01__08_00_00(self):
        ts = mktime(UTC_TUPLE_2026_11_01__08_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-11-01 01:00:00 PDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_11_01__08_59_59(self):
        ts = mktime(UTC_TUPLE_2026_11_01__08_59_59)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-11-01 01:59:59 PDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_11_01__09_00_00(self):
        ts = mktime(UTC_TUPLE_2026_11_01__09_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-11-01 01:00:00 PST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_11_01__10_00_00(self):
        ts = mktime(UTC_TUPLE_2026_11_01__10_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-11-01 02:00:00 PST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_11_01__08_30_00(self):
        ts = mktime(UTC_TUPLE_2026_11_01__08_30_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-11-01 01:30:00 PDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_10_24__22_59_59(self):
        ts = mktime(UTC_TUPLE_2026_10_24__22_59_59)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-10-24 15:59:59 PDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_10_24__23_00_00(self):
        ts = mktime(UTC_TUPLE_2026_10_24__23_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-10-24 16:00:00 PDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_10_24__23_59_59(self):
        ts = mktime(UTC_TUPLE_2026_10_24__23_59_59)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-10-24 16:59:59 PDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_10_25__00_00_00(self):
        ts = mktime(UTC_TUPLE_2026_10_25__00_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-10-24 17:00:00 PDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_10_25__01_00_00(self):
        ts = mktime(UTC_TUPLE_2026_10_25__01_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-10-24 18:00:00 PDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_10_25__02_00_00(self):
        ts = mktime(UTC_TUPLE_2026_10_25__02_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-10-24 19:00:00 PDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__00_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_29__00_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-03-28 17:00:00 PDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__00_59_59(self):
        ts = mktime(UTC_TUPLE_2026_03_29__00_59_59)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-03-28 17:59:59 PDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__01_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_29__01_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-03-28 18:00:00 PDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__01_59_59(self):
        ts = mktime(UTC_TUPLE_2026_03_29__01_59_59)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-03-28 18:59:59 PDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__02_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_29__02_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-03-28 19:00:00 PDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__02_59_59(self):
        ts = mktime(UTC_TUPLE_2026_03_29__02_59_59)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-03-28 19:59:59 PDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__03_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_29__03_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-03-28 20:00:00 PDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_29__04_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_29__04_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-03-28 21:00:00 PDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_08__09_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_08__09_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-03-08 01:00:00 PST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_08__09_59_59(self):
        ts = mktime(UTC_TUPLE_2026_03_08__09_59_59)
        tt = localtime(ts, self.parsed)
        assert_equal(0, tt[8])
        assert_equal('2026-03-08 01:59:59 PST', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_08__10_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_08__10_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-03-08 03:00:00 PDT', iso_like_str(tt, self.parsed))

    def test_localtime_2026_03_08__11_00_00(self):
        ts = mktime(UTC_TUPLE_2026_03_08__11_00_00)
        tt = localtime(ts, self.parsed)
        assert_equal(1, tt[8])
        assert_equal('2026-03-08 04:00:00 PDT', iso_like_str(tt, self.parsed))

"""
for x in dir():
    if x == 'MyBaseTestCase':
        continue
    object = globals()[x]
    print(x, object)
    if issubclass(object, MyBaseTestCase):# and object is not :
        print('\t',  object)
"""
for test_class in (  # FIXME, automate this
    UtcOffsets,
    GmtOffsets,
    GmtZeroOffsets,
    GmtMinusZeroOffsets,
    GmtPlusZeroOffsets,
    UsaLosAngeles,
    UsaLosAngeles_2am,
    UsaLosAngeles_2am_end_only,
    IndiaOffsets,
    UsaNewYork,
    UsaNewYork_2am,
    ChinaStandardTime,
    IndiaStandardTime,
    GermanyBerlin,
    GermanyBerlin_NoMins,
    UtcTimeZone,
    UkLondon,
    UkLondon_NoMins,
    UsaNewYork_TzList,
    UsaTexas,
    UsaLosAngeles_TzList,
    ):
        x = test_class()
        x.run()
print('Assertion failure_count (NOT test count) %d' % (failure_count,))
