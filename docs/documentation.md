# OverStim - Documentation

## Templates

```python
from typing import NamedTuple
from overstim.model import Point

class Template(NamedTuple):
    name: str
    points: tuple[Point, ...] = ()
    controller_offset: bool = False
    add_size_px: tuple[int, int] = (0, 0)
    detect_multiple: bool = False
    threshold: float = 0.9
    window_secs: float = 0.0
    low_priority: bool = False
    enemy_ui_color_inverted: bool = False
    friendly_ui_color_inverted: bool = False

class TemplateInfo(NamedTuple):
    score: float | None = None
    detections: int = 0
```

## Triggers

```python
from typing import NamedTuple
from overstim.model import Hero, Response

class Trigger(NamedTuple):
    name: str
    setting: str
    hero: Hero | None
    templates: tuple[str, ...]
    conditional: bool
    expiry_secs: float
    default_response: Response

class TriggerInfo(NamedTuple):
    score: float | None = None
    detections: int = 0
    triggers: int = 0
    intensities: list[float] = []
```

## Responses

```python
from typing import NamedTuple
from overstim.model import ResponseType, Pattern

class Response(NamedTuple):
    type: ResponseType = ResponseType.CONSTANT
    intensity: float = 0.1
    duration: float = 1.0
    pattern: Pattern = Pattern()
    pattern_loop: int = 1
    disconnect_buffer_secs: float = 0.0
```

## Controller

```python
from typing import NamedTuple
from overstim.model import Hero
from overstim.controller import TriggerInfo, TemplateInfo

class ControllerInfo(NamedTuple):
    modifier: float = 0.0
    vibe_intensity: float = 0.0
    current_hero: Hero = Hero.OTHER
    devices_connected: int = 0
    fps: int = 0
    calculation_time: float = 0.0
    trigger_infos: dict[str, TriggerInfo] = {}
    template_infos: dict[str, TemplateInfo] = {}
```
