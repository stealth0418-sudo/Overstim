#  OverStim - Controls sex toys based on the game Overwatch 2
#  Copyright (C) 2023-2025 cryo-es
#  Copyright (C) 2024-2025 Pharmercy69 <pharmercy69@protonmail.ch>
#
#  This program is free software: you can redistribute it and/or modify
#  it under the terms of the GNU Affero General Public License as
#  published by the Free Software Foundation, either version 3 of the
#  License, or (at your option) any later version.
#
#  This program is distributed in the hope that it will be useful,
#  but WITHOUT ANY WARRANTY; without even the implied warranty of
#  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#  GNU Affero General Public License for more details.
#
#  You should have received a copy of the GNU Affero General Public License
#  along with this program.  If not, see <https://www.gnu.org/licenses/>.
#
#  SPDX-License-Identifier: AGPL-3.0-or-later

from typing import NamedTuple

import psutil


class SystemMetrics(NamedTuple):
    memory_total_bytes: int
    memory_load_percent: float
    cpu_percent: list[float]


def get_system_metrics() -> SystemMetrics:
    # Memory information
    vm = psutil.virtual_memory()
    total_bytes = vm.total
    load_percent = vm.percent

    # CPU utilization per logical core
    # Non-blocking call instantly returns information since the previous call
    cpu_percent = psutil.cpu_percent(interval=None, percpu=True)

    return SystemMetrics(total_bytes, load_percent, cpu_percent)
