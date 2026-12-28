# Blackbody alignment hotfix verification

Hosted input: book-validation(5).zip and logs_141126514005.zip; ten blackbody desktop/tablet alignment failures.

CSS subgrids share the canvas row with the controls. Other activities and protected media unchanged. Toolbar wrapping scoped to Sandbox. Regression adds visible horizontal control clipping checks.

Local Chromium direct navigation blocked by administrator policy. Direct HTML injection with external requests blocked and Sandbox selected manually: 24 blackbody configurations measured; all ten required wide cases had zero center difference, all 24 had no horizontal document overflow or clipped controls. A separate combined test using wait_for_function timed out on five desktop blackbody cases and the overall command timed out after 35 completed cases (30 pass, 5 fail). Timing/readiness therefore remains unresolved; do not claim hosted acceptance. Native browser zoom and rendered iframe tests pending.

desktop 80 {'delta': 0, 'd': 1041.296875, 'c': 267, 'dy': 151, 'cy': 413.296875, 'overflow': False} []
desktop 90 {'delta': 0, 'd': 921.96875, 'c': 236.390625, 'dy': 151, 'cy': 413.296875, 'overflow': False} []
desktop 100 {'delta': 0, 'd': 826.796875, 'c': 212, 'dy': 151, 'cy': 413.296875, 'overflow': False} []
desktop 110 {'delta': 0, 'd': 748.796875, 'c': 192, 'dy': 259, 'cy': 521.296875, 'overflow': False} []
desktop 120 {'delta': 0, 'd': 684.0625, 'c': 175.390625, 'dy': 259, 'cy': 521.296875, 'overflow': False} []
desktop 125 {'delta': 0, 'd': 655.1875, 'c': 168.015625, 'dy': 259, 'cy': 521.296875, 'overflow': False} []
desktop 150 {'delta': 0, 'd': 540.53125, 'c': 138.609375, 'dy': 295, 'cy': 557.296875, 'overflow': False} []
desktop 200 {'delta': 0, 'd': 413.390625, 'c': 106, 'dy': 273, 'cy': 595.46875, 'overflow': False} []
tablet 80 {'delta': 0, 'd': 768.296875, 'c': 197, 'dy': 217, 'cy': 479.296875, 'overflow': False} []
tablet 90 {'delta': 0, 'd': 679.390625, 'c': 174.1875, 'dy': 283, 'cy': 545.296875, 'overflow': False} []
tablet 100 {'delta': 0, 'd': 608.390625, 'c': 156, 'dy': 283, 'cy': 545.296875, 'overflow': False} []
tablet 110 {'delta': 0, 'd': 549.890625, 'c': 141, 'dy': 331, 'cy': 593.296875, 'overflow': False} []
tablet 120 {'delta': 0, 'd': 501.53125, 'c': 128.609375, 'dy': 331, 'cy': 636.21875, 'overflow': False} []
tablet 125 {'delta': 0, 'd': 480.484375, 'c': 123.1875, 'dy': 331, 'cy': 636.21875, 'overflow': False} []
tablet 150 {'delta': 0, 'd': 411.0625, 'c': 105.390625, 'dy': 311, 'cy': 633.46875, 'overflow': False} []
tablet 200 {'delta': 942.46875, 'd': 390, 'c': 390, 'dy': 1349, 'cy': 361, 'overflow': False} []
phone 80 {'delta': 945.21875, 'd': 449, 'c': 449, 'dy': 1299, 'cy': 311, 'overflow': False} []
phone 90 {'delta': 942.46875, 'd': 397, 'c': 397, 'dy': 1349, 'cy': 361, 'overflow': False} []
phone 100 {'delta': 979.46875, 'd': 355, 'c': 355, 'dy': 1471, 'cy': 409, 'overflow': False} []
phone 110 {'delta': 991.59375, 'd': 321, 'c': 321, 'dy': 1495.25, 'cy': 409, 'overflow': False} []
phone 120 {'delta': 1020.515625, 'd': 292, 'c': 292, 'dy': 1558.5, 'cy': 455, 'overflow': False} []
phone 125 {'delta': 1020.515625, 'd': 280, 'c': 280, 'dy': 1558.5, 'cy': 455, 'overflow': False} []
phone 150 {'delta': 1058.890625, 'd': 230, 'c': 230, 'dy': 1730.125, 'cy': 584.375, 'overflow': False} []
phone 200 {'delta': 1174.6875, 'd': 168, 'c': 168, 'dy': 2041.625, 'cy': 739.375, 'overflow': False} []
