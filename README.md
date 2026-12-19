# Repository Coverage

[Full report](https://htmlpreview.github.io/?https://github.com/turbolooser/roommind/blob/python-coverage-comment-action-data/htmlcov/index.html)

| Name                                                               |    Stmts |     Miss |   Cover |   Missing |
|------------------------------------------------------------------- | -------: | -------: | ------: | --------: |
| custom\_components/roommind/\_\_init\_\_.py                        |      155 |       85 |     45% |41-43, 49-76, 99-100, 106-144, 149-166, 182-205, 240-244, 250-251, 270-271 |
| custom\_components/roommind/binary\_sensor.py                      |       80 |        0 |    100% |           |
| custom\_components/roommind/climate.py                             |      497 |        1 |     99% |       748 |
| custom\_components/roommind/config\_flow.py                        |       55 |        0 |    100% |           |
| custom\_components/roommind/const.py                               |      343 |        0 |    100% |           |
| custom\_components/roommind/control/\_\_init\_\_.py                |        0 |        0 |    100% |           |
| custom\_components/roommind/control/analytics\_simulator.py        |      257 |        2 |     99% |   93, 126 |
| custom\_components/roommind/control/direct\_valve.py               |      351 |       24 |     93% |551-559, 582-583, 587-592, 598-600, 624-625, 655-656 |
| custom\_components/roommind/control/mpc\_controller.py             |     2036 |       46 |     98% |392, 530-531, 537-538, 550-560, 1145-1147, 1369-1370, 1393, 1745, 2746, 2995, 2998, 3141-3143, 3170-3172, 3174-3186, 3215, 3418-3420, 3533-3535, 3563-3565, 4162, 4183, 4375, 4377, 4388, 4390, 4395, 4400, 4422, 4424 |
| custom\_components/roommind/control/mpc\_optimizer.py              |      509 |        2 |     99% |  764, 875 |
| custom\_components/roommind/control/residual\_heat.py              |       61 |        0 |    100% |           |
| custom\_components/roommind/control/solar.py                       |       83 |        1 |     99% |        75 |
| custom\_components/roommind/control/thermal\_model.py              |      586 |        2 |     99% | 553, 1372 |
| custom\_components/roommind/coordinator.py                         |     2374 |       66 |     97% |388-389, 837-838, 1183, 1254-1255, 2025-2026, 2045, 2047, 2796, 2868, 2901-2902, 2953, 3172, 3450-3453, 3670-3671, 4010-4011, 4154, 4163, 4185, 4193, 4199, 4390, 4395-4400, 4404, 4432, 4590-4591, 4618-4619, 4621-4622, 4653, 4672, 4675, 4691, 4694, 4697, 4704, 4819, 4822-4823, 4867-4868, 4878-4879, 5036, 5072-5073, 5169-5170, 5189, 5255-5256, 5275-5280, 5297-5298 |
| custom\_components/roommind/deprecation.py                         |       56 |        0 |    100% |           |
| custom\_components/roommind/diagnostics.py                         |      269 |        0 |    100% |           |
| custom\_components/roommind/managers/\_\_init\_\_.py               |        0 |        0 |    100% |           |
| custom\_components/roommind/managers/ac\_coil\_dry\_manager.py     |      250 |        0 |    100% |           |
| custom\_components/roommind/managers/ac\_dry\_manager.py           |      212 |        0 |    100% |           |
| custom\_components/roommind/managers/ac\_fan\_mode\_manager.py     |      100 |        0 |    100% |           |
| custom\_components/roommind/managers/air\_quality\_manager.py      |      148 |        0 |    100% |           |
| custom\_components/roommind/managers/battery\_manager.py           |      219 |        0 |    100% |           |
| custom\_components/roommind/managers/boost\_limit\_tracker.py      |      144 |        0 |    100% |           |
| custom\_components/roommind/managers/command\_backoff.py           |       53 |        0 |    100% |           |
| custom\_components/roommind/managers/compressor\_group\_manager.py |      326 |        3 |     99% |171, 334, 424 |
| custom\_components/roommind/managers/cover\_manager.py             |      227 |        0 |    100% |           |
| custom\_components/roommind/managers/cover\_orchestrator.py        |      305 |        3 |     99% |223, 698-699 |
| custom\_components/roommind/managers/decision\_log.py              |      203 |        6 |     97% |219, 228-231, 282 |
| custom\_components/roommind/managers/demand\_controller.py         |       52 |        0 |    100% |           |
| custom\_components/roommind/managers/device\_setpoint\_tracker.py  |      214 |        0 |    100% |           |
| custom\_components/roommind/managers/ekf\_training\_manager.py     |       71 |        0 |    100% |           |
| custom\_components/roommind/managers/head\_offset\_tracker.py      |       67 |        2 |     97% |    97, 99 |
| custom\_components/roommind/managers/heat\_source\_orchestrator.py |      126 |        1 |     99% |        69 |
| custom\_components/roommind/managers/humidity\_manager.py          |       99 |        0 |    100% |           |
| custom\_components/roommind/managers/mold\_manager.py              |      150 |        0 |    100% |           |
| custom\_components/roommind/managers/price\_manager.py             |       87 |        0 |    100% |           |
| custom\_components/roommind/managers/recent\_temps.py              |       66 |        0 |    100% |           |
| custom\_components/roommind/managers/residual\_heat\_tracker.py    |      202 |        4 |     98% |150, 153, 222-223 |
| custom\_components/roommind/managers/room\_fan\_manager.py         |       56 |        0 |    100% |           |
| custom\_components/roommind/managers/setback\_limit\_tracker.py    |      147 |        1 |     99% |       228 |
| custom\_components/roommind/managers/solar\_sensor\_manager.py     |      291 |        1 |     99% |       360 |
| custom\_components/roommind/managers/valve\_lead\_tracker.py       |      152 |        1 |     99% |       173 |
| custom\_components/roommind/managers/valve\_manager.py             |      114 |        3 |     97% |206, 214-215 |
| custom\_components/roommind/managers/weather\_manager.py           |       59 |        0 |    100% |           |
| custom\_components/roommind/managers/window\_manager.py            |       93 |        0 |    100% |           |
| custom\_components/roommind/repairs.py                             |       15 |        0 |    100% |           |
| custom\_components/roommind/sensor.py                              |      114 |        0 |    100% |           |
| custom\_components/roommind/services/\_\_init\_\_.py               |        0 |        0 |    100% |           |
| custom\_components/roommind/services/analytics\_service.py         |      232 |        0 |    100% |           |
| custom\_components/roommind/services/analytics\_stats.py           |      205 |        4 |     98% |80, 109, 117, 159 |
| custom\_components/roommind/services/model\_backtest.py            |       77 |        0 |    100% |           |
| custom\_components/roommind/store.py                               |      197 |        0 |    100% |           |
| custom\_components/roommind/switch.py                              |      122 |        0 |    100% |           |
| custom\_components/roommind/utils/\_\_init\_\_.py                  |        0 |        0 |    100% |           |
| custom\_components/roommind/utils/area\_utils.py                   |       36 |        0 |    100% |           |
| custom\_components/roommind/utils/device\_utils.py                 |      280 |        0 |    100% |           |
| custom\_components/roommind/utils/history\_store.py                |      186 |        2 |     99% |   100-101 |
| custom\_components/roommind/utils/mold\_utils.py                   |       34 |        0 |    100% |           |
| custom\_components/roommind/utils/notification\_utils.py           |      147 |        0 |    100% |           |
| custom\_components/roommind/utils/presence\_utils.py               |       59 |        0 |    100% |           |
| custom\_components/roommind/utils/price\_utils.py                  |      231 |        3 |     99% |99, 207, 221 |
| custom\_components/roommind/utils/schedule\_utils.py               |      365 |        3 |     99% |   558-560 |
| custom\_components/roommind/utils/sensor\_utils.py                 |       29 |        1 |     97% |        25 |
| custom\_components/roommind/utils/temp\_utils.py                   |       26 |        0 |    100% |           |
| custom\_components/roommind/websocket\_api.py                      |      432 |        3 |     99% |940, 1209-1214 |
| **TOTAL**                                                          | **14732** |  **270** | **98%** |           |


## Setup coverage badge

Below are examples of the badges you can use in your main branch `README` file.

### Direct image

[![Coverage badge](https://raw.githubusercontent.com/turbolooser/roommind/python-coverage-comment-action-data/badge.svg)](https://htmlpreview.github.io/?https://github.com/turbolooser/roommind/blob/python-coverage-comment-action-data/htmlcov/index.html)

This is the one to use if your repository is private or if you don't want to customize anything.

### [Shields.io](https://shields.io) Json Endpoint

[![Coverage badge](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/turbolooser/roommind/python-coverage-comment-action-data/endpoint.json)](https://htmlpreview.github.io/?https://github.com/turbolooser/roommind/blob/python-coverage-comment-action-data/htmlcov/index.html)

Using this one will allow you to [customize](https://shields.io/endpoint) the look of your badge.
It won't work with private repositories. It won't be refreshed more than once per five minutes.

### [Shields.io](https://shields.io) Dynamic Badge

[![Coverage badge](https://img.shields.io/badge/dynamic/json?color=brightgreen&label=coverage&query=%24.message&url=https%3A%2F%2Fraw.githubusercontent.com%2Fturbolooser%2Froommind%2Fpython-coverage-comment-action-data%2Fendpoint.json)](https://htmlpreview.github.io/?https://github.com/turbolooser/roommind/blob/python-coverage-comment-action-data/htmlcov/index.html)

This one will always be the same color. It won't work for private repos. I'm not even sure why we included it.

## What is that?

This branch is part of the
[python-coverage-comment-action](https://github.com/marketplace/actions/python-coverage-comment)
GitHub Action. All the files in this branch are automatically generated and may be
overwritten at any moment.