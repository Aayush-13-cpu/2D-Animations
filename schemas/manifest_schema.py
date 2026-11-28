from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field, model_validator


class Transform(BaseModel):
    x: float = 0
    y: float = 0
    scale: float = 1
    rotation: float = 0


class Camera(BaseModel):
    x: float = 0
    y: float = 0
    zoom: float = 1
    easing: Literal["linear", "easeInOutCubic", "easeOutBack", "spring"] = "easeInOutCubic"


class RigState(BaseModel):
    transform: Transform = Field(default_factory=Transform)
    expression: str = "neutral"
    mouth: str = "rest"
    visible: bool = True


class Character(BaseModel):
    id: str
    asset: str
    rig: RigState = Field(default_factory=RigState)


class Prop(BaseModel):
    id: str
    asset: str
    transform: Transform = Field(default_factory=Transform)
    enter_frame: int | None = None
    exit_frame: int | None = None
    visible: bool = True


class KineticText(BaseModel):
    text: str
    x: float
    y: float
    enter_frame: int
    exit_frame: int | None = None
    style: str = "title"


class Scene(BaseModel):
    id: str
    start_frame: int = Field(ge=0)
    end_frame: int = Field(gt=0)
    duration_frames: int | None = None
    background: str
    camera: Camera = Field(default_factory=Camera)
    camera_end: Camera | None = None
    characters: list[Character] = Field(default_factory=list)
    props: list[Prop] = Field(default_factory=list)
    text: list[KineticText] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_frame_range(self) -> "Scene":
        if self.end_frame <= self.start_frame:
            raise ValueError("Scene end_frame must be greater than start_frame")
        if self.duration_frames is not None and self.duration_frames != self.end_frame - self.start_frame:
            raise ValueError("duration_frames must equal end_frame - start_frame")
        return self


class Manifest(BaseModel):
    fps: int = Field(default=30, ge=1)
    width: int = Field(default=1920, ge=1)
    height: int = Field(default=1080, ge=1)
    title: str
    scenes: list[Scene] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_scene_order(self) -> "Manifest":
        previous_end = -1
        for scene in self.scenes:
            if scene.start_frame <= previous_end:
                raise ValueError("Scenes must be in ascending, non-overlapping frame order")
            previous_end = scene.end_frame
        return self


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python schemas/manifest_schema.py <manifest.json>", file=sys.stderr)
        return 2

    path = Path(sys.argv[1])
    try:
        manifest = Manifest.model_validate(json.loads(path.read_text(encoding="utf-8")))
    except (json.JSONDecodeError, OSError, ValueError) as exc:
        print(f"Invalid manifest: {exc}", file=sys.stderr)
        return 1

    print(
        json.dumps(
            {
                "valid": True,
                "fps": manifest.fps,
                "total_frames": manifest.scenes[-1].end_frame,
                "duration_seconds": manifest.scenes[-1].end_frame / manifest.fps,
                "scene_count": len(manifest.scenes),
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
