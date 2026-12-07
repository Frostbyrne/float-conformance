# numpy 2.5.5: `np.float32(str)` rounds twice (decimal → float64 → float32)

**Status: NEW** for string input. Related but different: numpy/numpy#20687 ("int to np.float32
conversion is not correctly rounded") and PR #33378 (Python ints to float32), both about integers.
numpy 2.5.5 is the latest release.

`np.float32("...")` and `np.array([...]).astype(np.float32)` parse the text as a float64 and then
cast. Results are wrong by 1 ulp at float32 halfway points, can overflow to inf for values that
round to FLT_MAX, and flush the smallest subnormal to 0. Full run: parse32 4,964 PARSE_MISROUND
(parse64 is clean).

Reproducer: `findings/repro/numpy/repro.py`

    harness/js-py/venv/bin/python -I findings/repro/numpy/repro.py

    1.0000000596046447753906251    np.float32 0x3f800000  astype 0x3f800000  correct 0x3f800001
    3.4028235677973366e38          np.float32 0x7f800000  astype 0x7f800000  correct 0x7f7fffff
    7.0064923216240854e-46         np.float32 0x00000000  astype 0x00000000  correct 0x00000001

Verified: oracle and glibc strtof agree with the "correct" column.
numpy does not document float32 string parsing as correctly rounded; filed here as a candidate bug
because the platform's `strtof` (and every other native binary32 parser in this lab) gets it right.
