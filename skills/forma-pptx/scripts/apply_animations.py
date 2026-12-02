"""Apply native Microsoft PowerPoint transitions & staged animations on Windows
to a .pptx built with shape tags: ANIM_S{step}_D{delay_ms}_{FADE|FLOAT|WIPE}_{seq}.

Requires Windows with Microsoft PowerPoint installed and pywin32.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

PP_EFFECT_FADE_SMOOTHLY = 3849
MSO_ANIM_EFFECT_FADE = 10
MSO_ANIM_EFFECT_ASCEND = 39
MSO_ANIM_EFFECT_WIPE = 22
MSO_ANIM_LEVEL_BY_NONE = 0
MSO_TRIGGER_ON_CLICK = 1
MSO_TRIGGER_WITH_PREV = 2
MSO_TRIGGER_AFTER_PREV = 3

TAG_RE = re.compile(r"^ANIM_S(\d+)_D(\d+)_(FADE|FLOAT|WIPE)_")


def apply_animations(pptx_path: Path) -> None:
    try:
        import win32com.client
    except ImportError as exc:
        raise RuntimeError("pywin32 and Windows Microsoft PowerPoint are required for COM animations") from exc

    ppt = win32com.client.Dispatch("PowerPoint.Application")
    pres = ppt.Presentations.Open(str(pptx_path.resolve()), WithWindow=False)

    total_effects = 0
    try:
        for s_idx in range(1, pres.Slides.Count + 1):
            slide = pres.Slides(s_idx)
            tr = slide.SlideShowTransition
            tr.EntryEffect = PP_EFFECT_FADE_SMOOTHLY
            tr.Duration = 0.45
            tr.AdvanceOnClick = True

            seq = slide.TimeLine.MainSequence
            while seq.Count > 0:
                seq.Item(1).Delete()

            groups: dict[int, list] = {}
            for sh_idx in range(1, slide.Shapes.Count + 1):
                sh = slide.Shapes(sh_idx)
                m = TAG_RE.match(sh.Name)
                if not m:
                    continue
                groups.setdefault(int(m.group(1)), []).append((int(m.group(2)), m.group(3), sh))

            for step in sorted(groups.keys()):
                items = sorted(groups[step], key=lambda x: x[0])
                for idx_in_group, (delay_ms, eff_kind, sh) in enumerate(items):
                    if eff_kind == "FLOAT":
                        eff_id, dur = MSO_ANIM_EFFECT_ASCEND, 0.42
                    elif eff_kind == "WIPE":
                        eff_id, dur = MSO_ANIM_EFFECT_WIPE, 0.38
                    else:
                        eff_id, dur = MSO_ANIM_EFFECT_FADE, 0.35

                    if idx_in_group == 0:
                        trigger = MSO_TRIGGER_AFTER_PREV if step == 0 else MSO_TRIGGER_ON_CLICK
                    else:
                        trigger = MSO_TRIGGER_WITH_PREV

                    eff = seq.AddEffect(Shape=sh, effectId=eff_id, Level=MSO_ANIM_LEVEL_BY_NONE, trigger=trigger)
                    eff.Timing.Duration = dur
                    eff.Timing.TriggerDelayTime = delay_ms / 1000.0
                    total_effects += 1
        pres.Save()
        print(f"[OK] Applied {total_effects} staged animations to {pptx_path.name}")
    finally:
        pres.Close()


def main() -> None:
    parser = argparse.ArgumentParser(description="Apply native staged PowerPoint animations via Windows COM")
    parser.add_argument("--input", required=True, help="Path to .pptx file")
    args = parser.parse_args()
    apply_animations(Path(args.input))


if __name__ == "__main__":
    main()
