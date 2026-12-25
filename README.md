# Repository Coverage

[Full report](https://htmlpreview.github.io/?https://github.com/turbolooser/roommind/blob/python-coverage-comment-action-data/htmlcov/index.html)

| Name                                                               |    Stmts |     Miss |   Cover |   Missing |
|------------------------------------------------------------------- | -------: | -------: | ------: | --------: |
| custom\_components/roommind/\_\_init\_\_.py                        |      156 |       86 |     45% |41-43, 49-76, 99-100, 106-144, 149-167, 183-206, 241-245, 251-252, 274-275 |
| custom\_components/roommind/binary\_sensor.py                      |       80 |        0 |    100% |           |
| custom\_components/roommind/climate.py                             |      497 |        1 |     99% |       748 |
| custom\_components/roommind/config\_flow.py                        |       55 |        0 |    100% |           |
| custom\_components/roommind/const.py                               |      382 |        0 |    100% |           |
| custom\_components/roommind/control/\_\_init\_\_.py                |        0 |        0 |    100% |           |
| custom\_components/roommind/control/analytics\_simulator.py        |      257 |        2 |     99% |   93, 126 |
| custom\_components/roommind/control/direct\_valve.py               |      351 |       24 |     93% |551-559, 582-583, 587-592, 598-600, 624-625, 655-656 |
| custom\_components/roommind/control/mpc\_controller.py             |     2137 |       50 |     98% |393, 531-532, 538-539, 551-561, 1177-1179, 1390-1391, 1400-1401, 1844, 2855, 3104, 3107, 3255-3257, 3284-3286, 3288-3300, 3343, 3552-3554, 3667-3669, 3699-3701, 4252, 4267, 4270, 4327, 4348, 4540, 4542, 4553, 4555, 4560, 4565, 4587, 4589 |
| custom\_components/roommind/control/mpc\_optimizer.py              |      509 |        2 |     99% |  764, 875 |
| custom\_components/roommind/control/residual\_heat.py              |       62 |        0 |    100% |           |
| custom\_components/roommind/control/solar.py                       |       83 |        1 |     99% |        75 |
| custom\_components/roommind/control/thermal\_model.py              |      586 |        2 |     99% | 553, 1372 |
| custom\_components/roommind/coordinator.py                         |     2816 |       80 |     97% |414-415, 1361, 1439-1441, 1448-1449, 1480-1481, 1515, 1521-1524, 1578-1579, 1637, 1721-1722, 2614, 2616, 3393, 3465, 3501-3502, 3553, 3772, 4055-4058, 4274-4275, 4618-4619, 4763, 4772, 4809, 4816, 4822, 5062, 5067-5072, 5076, 5104, 5262-5263, 5290-5291, 5293-5294, 5325, 5344, 5347, 5363, 5366, 5369, 5376, 5491, 5494-5495, 5539-5540, 5550-5551, 5707, 5743-5744, 5785, 5875, 5977, 6125-6126, 6145, 6211-6212, 6231-6236, 6253-6254 |
| custom\_components/roommind/deprecation.py                         |       56 |        0 |    100% |           |
| custom\_components/roommind/diagnostics.py                         |      270 |        0 |    100% |           |
| custom\_components/roommind/managers/\_\_init\_\_.py               |        0 |        0 |    100% |           |
| custom\_components/roommind/managers/ac\_coil\_dry\_manager.py     |      297 |        0 |    100% |           |
| custom\_components/roommind/managers/ac\_dry\_manager.py           |      212 |        0 |    100% |           |
| custom\_components/roommind/managers/ac\_fan\_mode\_manager.py     |      100 |        0 |    100% |           |
| custom\_components/roommind/managers/air\_quality\_manager.py      |      148 |        0 |    100% |           |
| custom\_components/roommind/managers/battery\_manager.py           |      219 |        0 |    100% |           |
| custom\_components/roommind/managers/boost\_limit\_tracker.py      |      144 |        0 |    100% |           |
| custom\_components/roommind/managers/circulation\_manager.py       |      198 |        0 |    100% |           |
| custom\_components/roommind/managers/command\_backoff.py           |       53 |        0 |    100% |           |
| custom\_components/roommind/managers/compressor\_group\_manager.py |      353 |        3 |     99% |196, 369, 469 |
| custom\_components/roommind/managers/cover\_manager.py             |      227 |        0 |    100% |           |
| custom\_components/roommind/managers/cover\_orchestrator.py        |      305 |        3 |     99% |223, 698-699 |
| custom\_components/roommind/managers/damper\_manager.py            |      270 |        1 |     99% |       334 |
| custom\_components/roommind/managers/decision\_log.py              |      203 |        6 |     97% |219, 228-231, 282 |
| custom\_components/roommind/managers/demand\_controller.py         |       52 |        0 |    100% |           |
| custom\_components/roommind/managers/device\_setpoint\_tracker.py  |      214 |        0 |    100% |           |
| custom\_components/roommind/managers/ekf\_training\_manager.py     |       71 |        0 |    100% |           |
| custom\_components/roommind/managers/head\_offset\_tracker.py      |       77 |        1 |     99% |       108 |
| custom\_components/roommind/managers/heat\_source\_orchestrator.py |      127 |        0 |    100% |           |
| custom\_components/roommind/managers/humidity\_manager.py          |       99 |        0 |    100% |           |
| custom\_components/roommind/managers/master\_setpoint.py           |       43 |        0 |    100% |           |
| custom\_components/roommind/managers/mold\_manager.py              |      150 |        0 |    100% |           |
| custom\_components/roommind/managers/price\_manager.py             |       87 |        0 |    100% |           |
| custom\_components/roommind/managers/recent\_temps.py              |       66 |        0 |    100% |           |
| custom\_components/roommind/managers/residual\_heat\_tracker.py    |      202 |        4 |     98% |150, 153, 222-223 |
| custom\_components/roommind/managers/room\_fan\_manager.py         |       56 |        0 |    100% |           |
| custom\_components/roommind/managers/setback\_limit\_tracker.py    |      147 |        1 |     99% |       228 |
| custom\_components/roommind/managers/shared\_device\_arbiter.py    |      263 |        3 |     99% |215, 356, 378 |
| custom\_components/roommind/managers/shared\_device\_controller.py |      384 |       15 |     96% |159, 258, 407-408, 481-482, 587-588, 605-610, 653-654, 672 |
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
| custom\_components/roommind/store.py                               |      225 |        0 |    100% |           |
| custom\_components/roommind/switch.py                              |      122 |        0 |    100% |           |
| custom\_components/roommind/utils/\_\_init\_\_.py                  |        0 |        0 |    100% |           |
| custom\_components/roommind/utils/area\_utils.py                   |       48 |        6 |     88% | 60-64, 67 |
| custom\_components/roommind/utils/device\_utils.py                 |      307 |        0 |    100% |           |
| custom\_components/roommind/utils/history\_store.py                |      186 |        2 |     99% |   100-101 |
| custom\_components/roommind/utils/mold\_utils.py                   |       34 |        0 |    100% |           |
| custom\_components/roommind/utils/notification\_utils.py           |      147 |        0 |    100% |           |
| custom\_components/roommind/utils/presence\_utils.py               |       59 |        0 |    100% |           |
| custom\_components/roommind/utils/price\_utils.py                  |      231 |        3 |     99% |99, 207, 221 |
| custom\_components/roommind/utils/schedule\_utils.py               |      365 |        3 |     99% |   558-560 |
| custom\_components/roommind/utils/sensor\_utils.py                 |       45 |        1 |     98% |        31 |
| custom\_components/roommind/utils/temp\_utils.py                   |       26 |        0 |    100% |           |
| custom\_components/roommind/websocket\_api.py                      |      524 |        6 |     99% |983, 986, 1004, 1125, 1396-1401 |
| **TOTAL**                                                          | **16735** |  **315** | **98%** |           |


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