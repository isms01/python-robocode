from dataclasses import dataclass


@dataclass
class RobotState:
    """車体中心の画面座標（右が +x、下が +y）と、右向きから反時計回りの角度（度）。"""

    x: float
    y: float
    theta: float
