"""Cross-platform Native OOXML + optional Windows COM Slide Transitions & Staged Animations.

Injects PowerPoint-compatible `<p:transition>` and `<p:timing>` directly into `.pptx` slides
on any OS (Windows, macOS, Linux), reading shape animation tags:
    ANIM_S{step}_D{delay_ms}_{FADE|FLOAT|WIPE|ZOOM}_{seq}

Also provides optional Windows PowerPoint COM post-processing (`--mode com`).

CLI:
    python apply_animations.py --input deck.pptx --transition fade --mode ooxml
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import Any

from pptx import Presentation
from pptx.oxml import parse_xml
from pptx.oxml.ns import nsdecls

TAG_RE = re.compile(r"^ANIM_S(\d+)_D(\d+)_(FADE|FLOAT|WIPE|ZOOM)_")

TRANSITION_TAGS = {"fade", "push", "wipe", "cover", "pull", "split", "cut", "morph", "none"}

COM_TRANSITIONS = {
    "fade": 3849,   # ppEffectFadeSmoothly
    "cut": 257,     # ppEffectCut
    "wipe": 2819,   # ppEffectWipeRight
    "push": 3844,   # ppEffectPushLeft
    "cover": 1284,  # ppEffectCoverLeft
    "pull": 2052,   # ppEffectUncoverLeft
    "split": 3585,  # ppEffectSplitHorizontalOut
    "morph": 3954,  # ppEffectMorphByObject
}

# PowerPoint COM Animation Constants
MSO_ANIM_EFFECT_FADE = 10
MSO_ANIM_EFFECT_ASCEND = 39
MSO_ANIM_EFFECT_WIPE = 22
MSO_ANIM_EFFECT_ZOOM = 53
MSO_ANIM_LEVEL_BY_NONE = 0
MSO_TRIGGER_ON_CLICK = 1
MSO_TRIGGER_WITH_PREV = 2
MSO_TRIGGER_AFTER_PREV = 3


def _speed_attr(duration_s: float) -> str:
    if duration_s <= 0.32:
        return "fast"
    if duration_s <= 0.65:
        return "med"
    return "slow"


def _remove_existing_transition_and_timing(sld_el) -> None:
    p_ns = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
    mc_ns = "{http://schemas.openxmlformats.org/markup-compatibility/2006}"
    for tag in (f"{p_ns}transition", f"{p_ns}timing", f"{mc_ns}AlternateContent"):
        for child in list(sld_el.findall(tag)):
            if tag == f"{mc_ns}AlternateContent":
                # Only remove AlternateContent blocks wrapping transitions
                if child.find(f".//{p_ns}transition") is None:
                    continue
            sld_el.remove(child)


def _insert_after_clr_map(sld_el, el) -> None:
    p_ns = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
    ext = sld_el.find(f"{p_ns}extLst")
    if ext is not None:
        ext.addprevious(el)
    else:
        sld_el.append(el)


def build_transition_element(
    kind: str = "fade",
    direction: str = "l",
    duration_s: float = 0.45,
    adv_click: bool = True,
    adv_after_ms: int | None = None,
):
    kind = (kind or "none").strip().lower()
    if kind == "none":
        return None

    spd = _speed_attr(duration_s)
    attrs = [f'spd="{spd}"', f'advClick="{"1" if adv_click else "0"}"']
    if adv_after_ms is not None and adv_after_ms > 0:
        attrs.append(f'advTm="{int(adv_after_ms)}"')
    attr_str = " ".join(attrs)
    d = direction if direction in ("l", "r", "u", "d") else "l"

    if kind == "morph":
        return parse_xml(
            '<mc:AlternateContent xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006" '
            'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
            '<mc:Choice xmlns:p159="http://schemas.microsoft.com/office/powerpoint/2015/09/main" Requires="p159">'
            f'<p:transition {attr_str}><p159:morph option="byObject"/></p:transition>'
            '</mc:Choice>'
            '<mc:Fallback>'
            f'<p:transition {attr_str}><p:fade/></p:transition>'
            '</mc:Fallback>'
            '</mc:AlternateContent>'
        )

    if kind == "push":
        inner = f'<p:push dir="{d}"/>'
    elif kind == "wipe":
        wd = direction if direction in ("l", "r", "u", "d") else "r"
        inner = f'<p:wipe dir="{wd}"/>'
    elif kind == "cover":
        inner = f'<p:cover dir="{d}"/>'
    elif kind == "pull":
        inner = f'<p:pull dir="{d}"/>'
    elif kind == "split":
        orient = "vert" if direction in ("v", "vert") else "horz"
        inner = f'<p:split orient="{orient}" dir="out"/>'
    elif kind == "cut":
        inner = '<p:cut/>'
    else:
        inner = '<p:fade/>'

    return parse_xml(f'<p:transition {nsdecls("p")} {attr_str}>{inner}</p:transition>')


def apply_slide_transition_ooxml(
    slide,
    kind: str = "fade",
    direction: str = "l",
    duration_s: float = 0.45,
    adv_click: bool = True,
    adv_after_ms: int | None = None,
) -> bool:
    sld_el = slide._element
    p_ns = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
    mc_ns = "{http://schemas.openxmlformats.org/markup-compatibility/2006}"
    for child in list(sld_el.findall(f"{p_ns}transition")):
        sld_el.remove(child)
    for child in list(sld_el.findall(f"{mc_ns}AlternateContent")):
        if child.find(f".//{p_ns}transition") is not None:
            sld_el.remove(child)

    tr_el = build_transition_element(kind, direction, duration_s, adv_click, adv_after_ms)
    if tr_el is None:
        return False

    timing_el = sld_el.find(f"{p_ns}timing")
    if timing_el is not None:
        timing_el.addprevious(tr_el)
    else:
        _insert_after_clr_map(sld_el, tr_el)
    return True


def _effect_xml(spid: int, delay_ms: int, kind: str, node_type: str, next_id) -> str:
    eff_kind = (kind or "FLOAT").upper()
    c_main = next_id()
    c_set = next_id()
    c_anim = next_id()

    if eff_kind == "WIPE":
        preset_id, preset_sub, dur_ms = 22, 8, 380
        anim_body = (
            f'<p:animEffect transition="in" filter="wipe(right)">'
            f'<p:cBhvr><p:cTn id="{c_anim}" dur="{dur_ms}"/>'
            f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cBhvr></p:animEffect>'
        )
    elif eff_kind == "ZOOM":
        preset_id, preset_sub, dur_ms = 53, 16, 380
        cw = next_id()
        ch = next_id()
        anim_body = (
            f'<p:animEffect transition="in" filter="fade">'
            f'<p:cBhvr><p:cTn id="{c_anim}" dur="{dur_ms}"/>'
            f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cBhvr></p:animEffect>'
            f'<p:anim calcmode="lin" valueType="num"><p:cBhvr><p:cTn id="{cw}" dur="{dur_ms}" fill="hold"/>'
            f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl><p:attrNameLst><p:attrName>ppt_w</p:attrName></p:attrNameLst></p:cBhvr>'
            f'<p:tavLst><p:tav tm="0"><p:val><p:strVal val="#ppt_w*.92"/></p:val></p:tav><p:tav tm="100000"><p:val><p:strVal val="#ppt_w"/></p:val></p:tav></p:tavLst></p:anim>'
            f'<p:anim calcmode="lin" valueType="num"><p:cBhvr><p:cTn id="{ch}" dur="{dur_ms}" fill="hold"/>'
            f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl><p:attrNameLst><p:attrName>ppt_h</p:attrName></p:attrNameLst></p:cBhvr>'
            f'<p:tavLst><p:tav tm="0"><p:val><p:strVal val="#ppt_h*.92"/></p:val></p:tav><p:tav tm="100000"><p:val><p:strVal val="#ppt_h"/></p:val></p:tav></p:tavLst></p:anim>'
        )
    elif eff_kind == "FADE":
        preset_id, preset_sub, dur_ms = 10, 0, 350
        anim_body = (
            f'<p:animEffect transition="in" filter="fade">'
            f'<p:cBhvr><p:cTn id="{c_anim}" dur="{dur_ms}"/>'
            f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cBhvr></p:animEffect>'
        )
    else:  # FLOAT / Ascend
        preset_id, preset_sub, dur_ms = 42, 0, 420
        cx = next_id()
        cy = next_id()
        anim_body = (
            f'<p:animEffect transition="in" filter="fade">'
            f'<p:cBhvr><p:cTn id="{c_anim}" dur="{dur_ms}"/>'
            f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cBhvr></p:animEffect>'
            f'<p:anim calcmode="lin" valueType="num"><p:cBhvr><p:cTn id="{cx}" dur="{dur_ms}" fill="hold"/>'
            f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl><p:attrNameLst><p:attrName>ppt_x</p:attrName></p:attrNameLst></p:cBhvr>'
            f'<p:tavLst><p:tav tm="0"><p:val><p:strVal val="#ppt_x"/></p:val></p:tav><p:tav tm="100000"><p:val><p:strVal val="#ppt_x"/></p:val></p:tav></p:tavLst></p:anim>'
            f'<p:anim calcmode="lin" valueType="num"><p:cBhvr><p:cTn id="{cy}" dur="{dur_ms}" fill="hold"/>'
            f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl><p:attrNameLst><p:attrName>ppt_y</p:attrName></p:attrNameLst></p:cBhvr>'
            f'<p:tavLst><p:tav tm="0"><p:val><p:strVal val="#ppt_y+.07"/></p:val></p:tav><p:tav tm="100000"><p:val><p:strVal val="#ppt_y"/></p:val></p:tav></p:tavLst></p:anim>'
        )

    return (
        f'<p:par><p:cTn id="{c_main}" presetID="{preset_id}" presetClass="entr" presetSubtype="{preset_sub}" '
        f'fill="hold" grpId="0" nodeType="{node_type}">'
        f'<p:stCondLst><p:cond delay="{int(delay_ms)}"/></p:stCondLst>'
        f'<p:childTnLst>'
        f'<p:set><p:cBhvr><p:cTn id="{c_set}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn>'
        f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl><p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr>'
        f'<p:to><p:strVal val="visible"/></p:to></p:set>'
        f'{anim_body}'
        f'</p:childTnLst></p:cTn></p:par>'
    )


def apply_slide_animations_ooxml(slide, override_kind: str | None = None) -> int:
    """Build native PowerPoint `<p:timing>` for all `ANIM_S...` tagged shapes on `slide`."""
    p_ns = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
    sld_el = slide._element
    for old in list(sld_el.findall(f"{p_ns}timing")):
        sld_el.remove(old)

    groups: dict[int, list[tuple[int, int, str, int]]] = {}
    for order_idx, sh in enumerate(slide.shapes):
        m = TAG_RE.match(sh.name or "")
        if not m:
            continue
        step = int(m.group(1))
        delay_ms = int(m.group(2))
        eff_kind = (override_kind or m.group(3)).upper()
        groups.setdefault(step, []).append((delay_ms, order_idx, eff_kind, int(sh.shape_id)))

    if not groups:
        return 0

    counter = {"v": 0}

    def next_id() -> int:
        counter["v"] += 1
        return counter["v"]

    root_id = next_id()  # 1
    main_seq_id = next_id()  # 2

    click_pars: list[str] = []
    bld_spids: list[int] = []
    effect_count = 0

    for step in sorted(groups.keys()):
        items = sorted(groups[step], key=lambda t: (t[0], t[1]))
        par_group_id = next_id()
        sub_par_id = next_id()

        if step == 0:
            st_cond = f'<p:stCondLst><p:cond delay="indefinite"/><p:cond evt="onBegin" delay="0"><p:tn val="{main_seq_id}"/></p:cond></p:stCondLst>'
        else:
            st_cond = '<p:stCondLst><p:cond delay="indefinite"/></p:stCondLst>'

        inner_effects: list[str] = []
        for idx_in_group, (delay_ms, _, eff_kind, spid) in enumerate(items):
            if idx_in_group == 0:
                ntype = "afterEffect" if step == 0 else "clickEffect"
            else:
                ntype = "withEffect"
            inner_effects.append(_effect_xml(spid, delay_ms, eff_kind, ntype, next_id))
            bld_spids.append(spid)
            effect_count += 1

        click_pars.append(
            f'<p:par><p:cTn id="{par_group_id}" fill="hold">{st_cond}<p:childTnLst>'
            f'<p:par><p:cTn id="{sub_par_id}" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst>'
            f'<p:childTnLst>{"".join(inner_effects)}</p:childTnLst></p:cTn></p:par>'
            f'</p:childTnLst></p:cTn></p:par>'
        )

    bld_xml = "".join(f'<p:bldP spid="{spid}" grpId="0"/>' for spid in bld_spids)
    timing_xml = (
        f'<p:timing {nsdecls("p")}><p:tnLst><p:par>'
        f'<p:cTn id="{root_id}" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst>'
        f'<p:seq concurrent="1" nextAc="seek"><p:cTn id="{main_seq_id}" dur="indefinite" nodeType="mainSeq">'
        f'<p:childTnLst>{"".join(click_pars)}</p:childTnLst></p:cTn>'
        f'<p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>'
        f'<p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst>'
        f'</p:seq></p:childTnLst></p:cTn></p:par></p:tnLst>'
        f'<p:bldLst>{bld_xml}</p:bldLst></p:timing>'
    )
    _insert_after_clr_map(sld_el, parse_xml(timing_xml))
    return effect_count


def apply_ooxml_pptx(
    pptx_path: Path,
    transition: str = "fade",
    direction: str = "l",
    duration_s: float = 0.45,
    override_anim_kind: str | None = None,
) -> tuple[int, int]:
    prs = Presentation(pptx_path)
    tr_count = 0
    anim_count = 0
    for slide in prs.slides:
        if apply_slide_transition_ooxml(slide, kind=transition, direction=direction, duration_s=duration_s):
            tr_count += 1
        anim_count += apply_slide_animations_ooxml(slide, override_kind=override_anim_kind)
    prs.save(pptx_path)
    print(f"[OK] OOXML animations applied to {pptx_path.name}: {tr_count} slide transitions ({transition}), {anim_count} staged effects")
    return tr_count, anim_count


def apply_com_animations(pptx_path: Path, transition: str = "fade", duration_s: float = 0.45) -> None:
    try:
        import win32com.client
    except ImportError as exc:
        raise RuntimeError("pywin32 and Windows Microsoft PowerPoint are required for COM animations") from exc

    ppt = win32com.client.Dispatch("PowerPoint.Application")
    pres = ppt.Presentations.Open(str(pptx_path.resolve()), WithWindow=False)

    tr_code = COM_TRANSITIONS.get(transition.lower(), 3849)
    total_effects = 0
    try:
        for s_idx in range(1, pres.Slides.Count + 1):
            slide = pres.Slides(s_idx)
            if transition.lower() != "none":
                tr = slide.SlideShowTransition
                tr.EntryEffect = tr_code
                tr.Duration = duration_s
                tr.AdvanceOnClick = True

            seq = slide.TimeLine.MainSequence
            while seq.Count > 0:
                seq.Item(1).Delete()

            groups: dict[int, list[Any]] = {}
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
                    elif eff_kind == "ZOOM":
                        eff_id, dur = MSO_ANIM_EFFECT_ZOOM, 0.38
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
        print(f"[OK] COM animations applied ({transition}): {total_effects} staged effects in {pptx_path.name}")
    finally:
        pres.Close()


def main() -> None:
    parser = argparse.ArgumentParser(description="Apply native PowerPoint transitions & staged animations (OOXML cross-platform or COM)")
    parser.add_argument("--input", required=True, help="Path to .pptx file")
    parser.add_argument("--transition", default="fade", choices=sorted(TRANSITION_TAGS), help="Slide transition preset")
    parser.add_argument("--dir", default="l", choices=["l", "r", "u", "d"], help="Direction for push/wipe/cover/pull transitions")
    parser.add_argument("--duration", type=float, default=0.45, help="Transition duration in seconds")
    parser.add_argument("--anim-style", default=None, choices=["FADE", "FLOAT", "WIPE", "ZOOM"], help="Optional override for staged shape animations")
    parser.add_argument("--mode", default="ooxml", choices=["ooxml", "com", "auto"], help="Injection engine (ooxml = cross-platform, com = Windows PowerPoint)")
    args = parser.parse_args()

    target = Path(args.input).resolve()
    if args.mode == "com":
        apply_com_animations(target, transition=args.transition, duration_s=args.duration)
    else:
        apply_ooxml_pptx(
            target,
            transition=args.transition,
            direction=args.dir,
            duration_s=args.duration,
            override_anim_kind=args.anim_style,
        )


if __name__ == "__main__":
    main()
