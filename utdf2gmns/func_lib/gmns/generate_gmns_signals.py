##############################################################
# Created Date: Monday, December 7th 2026
# Contact Info: luoxiangyong01@gmail.com
# Author/Copyright: Mr. Xiangyong Luo
##############################################################

"""Export the six signal tables in the GMNS specification."""

import csv
import json
import math
import re
from collections import defaultdict
from collections.abc import Iterator
from pathlib import Path
from tempfile import TemporaryDirectory

from utdf2gmns.func_lib.sumo.update_sumo_signal_from_utdf import (
    _build_signal_controller_mapping,
    _extract_float,
    _movement_is_uncontrolled,
    _normalize_utdf_node_id,
    _right_turn_allows_rtor,
    _right_turn_has_channelized_control,
)
from utdf2gmns.func_lib.utdf.cvt_utdf_lane_df_to_dict import cvt_lane_df_to_dict


# https://zephyr-data-specs.github.io/GMNS/spec/#signal_controller
SIGNAL_COLUMNS = {
    "signal_controller": ("controller_id",),
    "signal_coordination": (
        "coordination_id",
        "timing_plan_id",
        "controller_id",
        "coord_contr_id",
        "coord_phase",
        "coord_ref_to",
        "offset",
    ),
    "signal_detector": (
        "detector_id",
        "controller_id",
        "signal_phase_num",
        "link_id",
        "start_lane",
        "end_lane",
        "ref_node_id",
        "det_zone_lr",
        "det_zone_front",
        "det_zone_back",
        "det_type",
    ),
    "signal_phase_mvmt": ("signal_phase_mvmt_id", "timing_phase_id", "mvmt_id", "link_id", "protection"),
    "signal_timing_plan": ("timing_plan_id", "controller_id", "timeday_id", "time_day", "cycle_length"),
    "signal_timing_phase": (
        "timing_phase_id",
        "timing_plan_id",
        "signal_phase_num",
        "min_green",
        "max_green",
        "extension",
        "clearance",
        "walk_time",
        "ped_clearance",
        "ring",
        "barrier",
        "position",
    ),
}

UTDF_OFFSET_REFERENCES = {0: "begin_of_green", 1: "begin_of_yellow", 2: "begin_of_red", 3: "begin_of_green"}
UTDF_DETECTOR_TYPES = {1: "call", 2: "extend", 3: "call_and_extend"}
ALL_DAY_TIME_SET = "11111111_0000_2400"


def _number(value: object, maximum: float = math.inf) -> float | None:
    """Read a nonnegative GMNS number and leave invalid optional cells blank."""
    number = _extract_float(value, default=math.nan)
    return number if math.isfinite(number) and 0 <= number <= maximum else None


def _timing_phase(plan_id: str, phase_name: str, phase: dict, pretimed: bool) -> dict | None:
    """Translate a UTDF phase to its GMNS timing row."""
    min_green = _number(phase.get("MinGreen"))
    if min_green is None or not phase_name.startswith("D") or not phase_name[1:].isdecimal():
        return None

    phase_num = int(phase_name[1:])
    brp_match = re.fullmatch(r"([0-9]{2,3})(?:\.0+)?", str(phase.get("BRP", "")).strip())
    if brp_match is None:
        return None
    # UTDF stores barrier, ring, position. Older inputs can omit position.
    brp = brp_match[1]
    barrier, ring = int(brp[0]), int(brp[1])
    position = int(brp[2]) if len(brp) == 3 else phase_num

    max_green = _number(phase.get("MaxGreen"))
    yellow = _number(phase.get("Yellow"))
    all_red = _number(phase.get("AllRed"))
    clearance = None
    if yellow is not None or all_red is not None:
        clearance = _number(round((yellow or 0) + (all_red or 0), 6), maximum=120)

    return {
        "timing_phase_id": f"{plan_id}_{phase_name}",
        "timing_plan_id": plan_id,
        "signal_phase_num": phase_num,
        "min_green": max_green if pretimed and max_green is not None else min_green,
        "max_green": None if pretimed else max_green,
        "extension": None if pretimed else _number(phase.get("VehExt"), maximum=120),
        "clearance": clearance,
        "walk_time": _number(phase.get("Walk"), maximum=120),
        "ped_clearance": _number(phase.get("DontWalk"), maximum=120),
        "ring": ring,
        "barrier": barrier,
        "position": position,
    }


def _coordination_phase(timeplan: dict, phases: dict, cycle_length: float | None) -> int | None:
    """Resolve Synchro's single or paired offset reference to one GMNS phase."""
    reference = _number(timeplan.get("Reference Phase"), maximum=3232)
    if reference is None or not reference.is_integer():
        return None
    # For example, UTDF encodes phases 2 and 6 together as 206.
    candidates = [
        phase_num
        for phase_num in dict.fromkeys(divmod(int(reference), 100))
        if 0 < phase_num <= 32 and f"D{phase_num}" in phases
    ]
    if len(candidates) == 1:
        return candidates[0]

    offset = _number(timeplan.get("Offset"))
    style = _number(timeplan.get("Referenced To"))
    event = {0: "Start", 1: "Yield", 2: "Yield", 3: "Start", 4: "Yield170"}.get(style)
    if len(candidates) != 2 or offset is None or not cycle_length or event is None:
        return None

    distances = {}
    for phase_num in candidates:
        phase = phases[f"D{phase_num}"]
        event_time = _number(phase.get(event))
        if event_time is None:
            return None
        if style == 2:
            yellow = _number(phase.get("Yellow"))
            if yellow is None:
                return None
            event_time += yellow
        half_cycle = cycle_length / 2
        distances[phase_num] = abs((event_time - offset + half_cycle) % cycle_length - half_cycle)
    return min(distances, key=distances.__getitem__)


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def _detector_rows(
    movement: dict[str, str],
    lane: dict,
    controller_id: str,
    phases: dict,
    link_lengths: dict[str, float | None],
    lane_numbers_by_index: dict[tuple[str, int], int],
    bay_connectors: dict[str, dict[str, str]],
    meters_per_unit: float,
) -> Iterator[dict]:
    """Place the lane group's detectors on the exported approach links."""
    phase_num = _number(lane.get("ExtendPhase")) or _number(lane.get("DetectPhase1"))
    if not phase_num or not phase_num.is_integer() or f"D{int(phase_num)}" not in phases:
        return

    stop_link_id = movement["ib_link_id"]
    if stop_link_id not in link_lengths:
        return
    stop_link_length = link_lengths[stop_link_id]
    stop_lanes = {int(lane_num) for lane_num in movement["ib_lane_indices"].split(",")}
    detector_count = _number(lane.get("numDetects"), maximum=5)
    detector_count = int(detector_count) if detector_count is not None else 5
    for index in range(1, detector_count + 1):
        position = _number(lane.get(f"DetectPos{index}"))
        if position is None:
            continue
        distance_m = round(position * meters_per_unit, 6)

        link_id = stop_link_id
        lane_indices = stop_lanes
        if stop_link_length is not None and distance_m > stop_link_length:
            connector = bay_connectors.get(stop_link_id)
            if connector is None:
                continue
            link_id = connector["ib_link_id"]
            if link_id not in link_lengths:
                continue
            main_link_length = link_lengths[link_id]
            if main_link_length is not None and distance_m > stop_link_length + main_link_length:
                continue
            lane_indices = {
                int(main_lane)
                for main_lane, stop_lane in zip(
                    connector["ib_lane_indices"].split(","),
                    connector["ob_lane_indices"].split(","),
                )
                if int(stop_lane) in stop_lanes
            }
            if not lane_indices:
                continue

        # SUMO indices run from right to left, including in the turn-bay connectors.
        left_lane = lane_numbers_by_index.get((link_id, max(lane_indices)))
        right_lane = lane_numbers_by_index.get((link_id, min(lane_indices)))
        if left_lane is None or right_lane is None:
            continue

        size = _number(lane.get(f"DetectSize{index}"))
        yield {
            "detector_id": f"{movement['mvmt_id']}_{index}",
            "controller_id": controller_id,
            "signal_phase_num": int(phase_num),
            "link_id": link_id,
            "start_lane": left_lane,
            "end_lane": right_lane if len(lane_indices) > 1 else None,
            "ref_node_id": movement["node_id"],
            "det_zone_lr": distance_m,
            "det_zone_front": distance_m if size is not None else None,
            "det_zone_back": round((position + size) * meters_per_unit, 6) if size is not None else None,
            "det_type": UTDF_DETECTOR_TYPES.get(_number(lane.get(f"DetectType{index}"))),
        }


def _build_signal_tables(
    utdf_dict: dict,
    signals_by_node: dict,
    output_dir: Path,
    net_unit: str,
) -> dict[str, list[dict]]:
    """Join UTDF timings and local lane groups to the exported network."""
    tables: dict[str, list[dict]] = {name: [] for name in SIGNAL_COLUMNS}
    if not signals_by_node:
        return tables

    timeplans = defaultdict(dict)
    timeplan_df = utdf_dict.get("Timeplans")
    if timeplan_df is not None and {"INTID", "RECORDNAME", "DATA"}.issubset(timeplan_df.columns):
        for node_id, record_name, value in timeplan_df[["INTID", "RECORDNAME", "DATA"]].itertuples(
            index=False,
            name=None,
        ):
            timeplans[_normalize_utdf_node_id(node_id)][str(record_name).strip()] = value

    controller_mapping = _build_signal_controller_mapping(timeplan_df)
    controller_by_node = {node_id: controller_mapping.get(node_id, node_id) for node_id in signals_by_node}
    signals_by_controller = {}
    for node_id, phases in signals_by_node.items():
        signals_by_controller.setdefault(controller_by_node[node_id], phases)

    phases_by_controller = {}
    masters_by_cycle = defaultdict(list)
    for controller_id, phases in signals_by_controller.items():
        timeplan = timeplans[controller_id]
        pretimed = _number(timeplan.get("Control Type")) == 0
        valid_phases = {}
        for phase_name, phase in phases.items():
            phase_row = _timing_phase(controller_id, phase_name, phase, pretimed)
            if phase_row:
                tables["signal_timing_phase"].append(phase_row)
                valid_phases[phase_name] = phase
        if not valid_phases:
            continue

        phases_by_controller[controller_id] = valid_phases
        cycle_length = _number(timeplan.get("Cycle Length"), maximum=600)
        tables["signal_controller"].append({"controller_id": controller_id})
        tables["signal_timing_plan"].append(
            {
                "timing_plan_id": controller_id,
                "controller_id": controller_id,
                "time_day": ALL_DAY_TIME_SET,
                "cycle_length": cycle_length,
            }
        )
        if cycle_length and _number(timeplan.get("Master")) == 1:
            masters_by_cycle[cycle_length].append(controller_id)

    for plan in tables["signal_timing_plan"]:
        controller_id = plan["controller_id"]
        timeplan = timeplans[controller_id]
        cycle_length = plan["cycle_length"]
        masters = masters_by_cycle.get(cycle_length, [])
        offset = _number(timeplan.get("Offset"))
        control_type = _number(timeplan.get("Control Type"))
        if control_type == 1 or (control_type not in (2, 3) and not (offset or masters)):
            continue
        tables["signal_coordination"].append(
            {
                "coordination_id": controller_id,
                "timing_plan_id": plan["timing_plan_id"],
                "controller_id": controller_id,
                "coord_contr_id": masters[0] if len(masters) == 1 and masters[0] != controller_id else None,
                "coord_phase": _coordination_phase(timeplan, phases_by_controller[controller_id], cycle_length),
                "coord_ref_to": UTDF_OFFSET_REFERENCES.get(_number(timeplan.get("Referenced To"))),
                "offset": offset,
            }
        )

    if not phases_by_controller:
        return tables

    lanes_df = utdf_dict.get("Lanes")
    lanes_by_node = (
        {}
        if lanes_df is None
        else {_normalize_utdf_node_id(node_id): lanes for node_id, lanes in cvt_lane_df_to_dict(lanes_df).items()}
    )
    movements = _read_csv(output_dir / "movement.csv")
    node_ids = {row["node_id"] for row in _read_csv(output_dir / "node.csv")}
    link_lengths = {row["link_id"]: _number(row["length_m"]) for row in _read_csv(output_dir / "link.csv")}
    lane_numbers_by_index = {
        (row["link_id"], int(row.get("sumo_lane_index", row["lane_num"]))): int(row["lane_num"])
        for row in _read_csv(output_dir / "lane.csv")
    }
    bay_connectors = {row["ob_link_id"]: row for row in movements if row["movement_name"] == "TURN_BAY_CONNECTOR"}
    meters_per_unit = 0.3048 if "feet" in net_unit else 1.0

    for movement in movements:
        node_id = movement["node_id"]
        controller_id = controller_by_node.get(node_id)
        phases = phases_by_controller.get(controller_id)
        if not phases:
            continue
        name = movement["movement_name"]
        lane = lanes_by_node.get(node_id, {}).get(name, {})
        if _movement_is_uncontrolled(lane) or _right_turn_has_channelized_control(name, lane):
            continue

        movement_id = movement["mvmt_id"]
        rtor = _right_turn_allows_rtor(name, lane)
        for phase_name in phases:
            local_phase = signals_by_node[node_id].get(phase_name, {})
            if name in local_phase.get("protected", []):
                protection = "protected"
            elif name in local_phase.get("permitted", []):
                protection = "permitted"
            else:
                continue
            for permission in (protection, "rtor") if rtor else (protection,):
                tables["signal_phase_mvmt"].append(
                    {
                        "signal_phase_mvmt_id": f"{movement_id}_{phase_name}_{permission}",
                        "timing_phase_id": f"{controller_id}_{phase_name}",
                        "mvmt_id": movement_id,
                        "protection": permission,
                    }
                )

        if node_id in node_ids:
            tables["signal_detector"].extend(
                _detector_rows(
                    movement,
                    lane,
                    controller_id,
                    phases,
                    link_lengths,
                    lane_numbers_by_index,
                    bay_connectors,
                    meters_per_unit,
                )
            )

    return tables


def generate_gmns_signals(utdf_dict: dict, signal_control: dict, output_dir: str | Path, net_unit: str) -> None:
    """Write signal JSON and GMNS CSVs alongside the exported network tables.

    Args:
        utdf_dict: Parsed UTDF data containing Timeplans and Lanes records.
        signal_control: Parsed signal timing and movement data keyed by local node.
        output_dir: Directory containing the exported GMNS network CSVs.
        net_unit: UTDF units used to interpret detector positions and sizes.
    """
    output_dir = Path(output_dir)
    normalized_signals = {
        normalized_id: phases
        for node_id, phases in signal_control.items()
        if (normalized_id := _normalize_utdf_node_id(node_id))
    }
    tables = _build_signal_tables(utdf_dict, normalized_signals, output_dir, net_unit)
    signal_json = json.dumps(normalized_signals)
    with TemporaryDirectory(dir=output_dir) as staging_dir:
        staging_path = Path(staging_dir)
        for table_name, columns in SIGNAL_COLUMNS.items():
            with (staging_path / f"{table_name}.csv").open("w", encoding="utf-8", newline="") as file:
                writer = csv.DictWriter(file, fieldnames=columns)
                writer.writeheader()
                writer.writerows(tables[table_name])
        # for filename in ("signal.json",):
        #     (staging_path / filename).write_text(signal_json, encoding="utf-8")

        for staged_file in staging_path.iterdir():
            staged_file.replace(output_dir / staged_file.name)
