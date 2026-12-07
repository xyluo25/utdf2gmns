"""Regression tests for GMNS turn-bay export consistency."""

import json

import pandas as pd
import pytest
from shapely import wkt

from utdf2gmns import UTDF2GMNS
from utdf2gmns.func_lib.gmns.generate_lane_movement import (
    generate_gmns_lane,
    generate_gmns_link,
    generate_gmns_movement,
    generate_gmns_node,
)


NETWORK_TABLE_HEADERS = {
    "node": "node_id,name,x_coord,y_coord,z_coord,node_type,ctrl_type,zone_id,parent_node_id",
    "link": "link_id,name,from_node_id,to_node_id,directed,geometry_id,geometry,parent_link_id,dir_flag,length,grade,"
    "facility_type,capacity,free_speed,lanes,bike_facility,ped_facility,parking,allowed_uses,toll,jurisdiction,row_width",
    "lane": "lane_id,link_id,lane_num,allowed_uses,r_barrier,l_barrier,width",
    "movement": "mvmt_id,node_id,name,ib_link_id,start_ib_lane,end_ib_lane,ob_link_id,start_ob_lane,end_ob_lane,type,"
    "penalty,capacity,ctrl_type,mvmt_code,allowed_uses,geometry",
}

SIGNAL_TABLE_HEADERS = {
    "signal_controller": "controller_id",
    "signal_coordination": "coordination_id,timing_plan_id,controller_id,coord_contr_id,coord_phase,coord_ref_to,offset",
    "signal_detector": "detector_id,controller_id,signal_phase_num,link_id,start_lane,end_lane,ref_node_id,"
    "det_zone_lr,det_zone_front,det_zone_back,det_type",
    "signal_phase_mvmt": "signal_phase_mvmt_id,timing_phase_id,mvmt_id,link_id,protection",
    "signal_timing_plan": "timing_plan_id,controller_id,timeday_id,time_day,cycle_length",
    "signal_timing_phase": "timing_phase_id,timing_plan_id,signal_phase_num,min_green,max_green,extension,"
    "clearance,walk_time,ped_clearance,ring,barrier,position",
}


def _blank_link_row(record_name: str, intersection_id: str) -> dict[str, str]:
    """Create one UTDF Links row with the standard direction columns."""
    return {
        "RECORDNAME": record_name,
        "INTID": intersection_id,
        "NB": "",
        "SB": "",
        "EB": "",
        "WB": "",
        "NE": "",
        "NW": "",
        "SE": "",
        "SW": "",
    }


def _blank_lane_row(record_name: str, intersection_id: str) -> dict[str, str]:
    """Create one UTDF Lanes row with the movement columns used in this test."""
    return {
        "RECORDNAME": record_name,
        "INTID": intersection_id,
        "NBR": "",
        "NBT": "",
        "NBL": "",
        "SBR": "",
        "SBT": "",
        "SBL": "",
    }


def _build_turn_bay_utdf_dict() -> dict:
    """Build a small UTDF-like dictionary with turn bays on source and target links."""
    link_rows = []

    for record_name, value in {
        "Up ID": "2",
        "Name": "Test Avenue",
        "Lanes": "5",
        "Distance": "1000",
        "Speed": "35",
        "Grade": "-2.5",
    }.items():
        row = _blank_link_row(record_name, "1")
        row["NB"] = value
        link_rows.append(row)

    for record_name, value in {
        "Up ID": "1",
        "Lanes": "5",
        "Distance": "1000",
        "Speed": "35",
    }.items():
        row = _blank_link_row(record_name, "3")
        row["NB"] = value
        link_rows.append(row)

    lane_rows = []
    int_1_values = {
        "Up Node": {"NBR": "2", "NBT": "2", "NBL": "2"},
        "Dest Node": {"NBR": "3", "NBT": "3", "NBL": "3"},
        "Lanes": {"NBR": "1", "NBT": "3", "NBL": "1"},
        "Storage": {"NBR": "100", "NBL": "100"},
        "Taper": {"NBR": "25", "NBL": "25"},
        "Speed": {"NBR": "35", "NBT": "35", "NBL": "35"},
        "Volume": {"NBR": "100", "NBT": "200", "NBL": "50"},
        "numDetects": {"NBR": "1"},
    }
    for record_name, movement_values in int_1_values.items():
        row = _blank_lane_row(record_name, "1")
        row.update(movement_values)
        lane_rows.append(row)

    int_3_values = {
        "Up Node": {"SBR": "1", "SBT": "1", "SBL": "1"},
        "Dest Node": {"SBR": "6", "SBT": "7", "SBL": "8"},
        "Lanes": {"SBR": "1", "SBT": "3", "SBL": "1"},
        "Storage": {"SBR": "100", "SBL": "100"},
        "Taper": {"SBR": "25", "SBL": "25"},
        "Speed": {"SBR": "35", "SBT": "35", "SBL": "35"},
        "Volume": {"SBR": "0", "SBT": "0", "SBL": "0"},
        "numDetects": {},
    }
    for record_name, movement_values in int_3_values.items():
        row = _blank_lane_row(record_name, "3")
        row.update(movement_values)
        lane_rows.append(row)

    return {
        "Links": pd.DataFrame(link_rows),
        "Lanes": pd.DataFrame(lane_rows),
        "network_nodes": {
            "1": {
                "x_coord": -111.0000, "y_coord": 33.0000, "TYPE_DESC": "Signalized",
                "DESCRIPTION": "Test Intersection", "Z": "100", "local_note": "custom field",
            },
            "2": {"x_coord": -111.0100, "y_coord": 33.0000, "TYPE_DESC": "Signalized"},
            "3": {"x_coord": -111.0000, "y_coord": 33.0100, "TYPE_DESC": "Signalized"},
        },
    }


def test_gmns_export_uses_sumo_turn_bay_topology(tmp_path):
    """GMNS node/link/lane/movement files should match SUMO turn-bay splits."""
    utdf_dict = _build_turn_bay_utdf_dict()
    node_file = tmp_path / "node.csv"
    link_file = tmp_path / "link.csv"
    lane_file = tmp_path / "lane.csv"
    movement_file = tmp_path / "movement.csv"

    generate_gmns_node(utdf_dict, str(node_file), net_unit="feet, mph")
    generate_gmns_link(utdf_dict, str(link_file), net_unit="feet, mph")
    generate_gmns_lane(utdf_dict, str(lane_file), net_unit="feet, mph")
    generate_gmns_movement(utdf_dict, str(movement_file), net_unit="feet, mph")

    for table_name, columns in NETWORK_TABLE_HEADERS.items():
        header = pd.read_csv(tmp_path / f"{table_name}.csv", nrows=0).columns
        official_columns = columns.split(",")
        assert list(header[:len(official_columns)]) == official_columns

    nodes = pd.read_csv(node_file, dtype={"node_id": "string", "INTID": "string"})
    node_ids = set(nodes["node_id"].astype(str))
    assert "2_1_bay_node" in node_ids
    assert nodes["node_id"].equals(nodes["INTID"])
    intersection = nodes.set_index("node_id").loc["1"]
    assert intersection["name"] == "Test Intersection"
    assert intersection["z_coord"] == pytest.approx(30.48)
    assert intersection["ctrl_type"] == "signal"
    assert intersection["local_note"] == "custom field"

    links = pd.read_csv(link_file).set_index("link_id")
    assert set(links["from_node_id"].astype(str)).issubset(node_ids)
    assert set(links["to_node_id"].astype(str)).issubset(node_ids)
    assert links.index.astype(str).is_unique
    assert links.loc["2_1", "to_node_id"] == "2_1_bay_node"
    assert links.loc["2_1", "lanes"] == 3
    assert links.loc["2_1", "total_lanes"] == 3
    assert links.loc["2_1_bay", "from_node_id"] == "2_1_bay_node"
    assert links.loc["2_1_bay", "lanes"] == 3
    assert links.loc["2_1_bay", "total_lanes"] == 5
    assert links["directed"].all()
    assert links.loc["2_1_bay", "name"] == "Test Avenue"
    assert links.loc["2_1_bay", "grade"] == -2.5
    assert links.loc["2_1_bay", "length"] == pytest.approx(links.loc["2_1_bay", "length_m"] / 1000, abs=1e-6)
    assert links.loc["2_1_bay", "free_speed"] == pytest.approx(56.32704)

    lanes = pd.read_csv(lane_file).set_index("lane_id")
    assert lanes.index.astype(str).is_unique
    assert set(lanes["link_id"].astype(str)).issubset(set(links.index.astype(str)))
    assert len(lanes[lanes["link_id"] == "2_1"]) == 3
    assert len(lanes[lanes["link_id"] == "2_1_bay"]) == 5
    assert lanes.loc[lanes["link_id"] == "2_1", "lane_num"].tolist() == [3, 2, 1]
    assert lanes.loc[lanes["link_id"] == "2_1_bay", "lane_num"].tolist() == [4, 3, 2, 1, -1]
    assert lanes.loc[lanes["link_id"] == "2_1_bay", "sumo_lane_index"].tolist() == [0, 1, 2, 3, 4]
    assert lanes.loc["2_1_bay_0", "width"] == pytest.approx(3.6576)
    assert lanes.loc["2_1_bay_0", "type"] == "right"
    assert lanes.loc["2_1_bay_0", "movement_name"] == "NBR"
    assert links.loc["2_1_bay", "geometry"].startswith("POLYGON")
    assert lanes.loc["2_1_bay_0", "geometry"].startswith("POLYGON")
    assert lanes.loc["2_1_bay_0", "geometry"] != lanes.loc["2_1_bay_4", "geometry"]
    right_lane_polygon = wkt.loads(lanes.loc["2_1_bay_0", "geometry"])
    adjacent_lane_polygon = wkt.loads(lanes.loc["2_1_bay_1", "geometry"])
    assert right_lane_polygon.is_valid
    assert adjacent_lane_polygon.is_valid
    assert right_lane_polygon.area > 0
    assert adjacent_lane_polygon.area > 0
    assert right_lane_polygon.intersection(adjacent_lane_polygon).area < 1e-12

    movements = pd.read_csv(movement_file, dtype=str, keep_default_na=False)
    source_connector = movements[
        (movements["movement_name"] == "TURN_BAY_CONNECTOR")
        & (movements["ib_link_id"] == "2_1")
    ].iloc[0]
    assert set(movements["node_id"].astype(str)).issubset(node_ids)
    assert set(movements["ib_link_id"].astype(str)).issubset(set(links.index.astype(str)))
    assert set(movements["ob_link_id"].astype(str)).issubset(set(links.index.astype(str)))
    assert source_connector["node_id"] == "2_1_bay_node"
    assert source_connector["control"] == "free"
    assert source_connector["ctrl_type"] == "no_control"
    assert (source_connector["start_ib_lane"], source_connector["end_ib_lane"]) == ("1", "3")
    assert (source_connector["start_ob_lane"], source_connector["end_ob_lane"]) == ("-1", "4")

    right_turn = movements[movements["movement_name"] == "NBR"].iloc[0]
    assert right_turn["ib_link_id"] == "2_1_bay"
    assert right_turn["ob_link_id"] == "1_3"
    assert right_turn["ob_lane_indices"] == "0"
    assert (right_turn["start_ib_lane"], right_turn["end_ib_lane"]) == ("4", "")
    assert (right_turn["start_ob_lane"], right_turn["end_ob_lane"]) == ("3", "")
    assert right_turn["mvmt_code"] == "NBR"


@pytest.mark.parametrize(("upstream_x", "stop_link_id"), [(-111.0100, "2_1_bay"), (-111.00005, "2_1")])
def test_permanent_lanes_exclude_only_added_storage_lanes(tmp_path, upstream_x, stop_link_id):
    utdf_dict = _build_turn_bay_utdf_dict()
    utdf_dict["network_nodes"]["2"]["x_coord"] = upstream_x
    lanes = utdf_dict["Lanes"]
    lanes.loc[(lanes["INTID"] == "1") & (lanes["RECORDNAME"] == "Lanes"), "NBL"] = "2"
    utdf_dict["Lanes"] = pd.concat([lanes, pd.DataFrame([
        {**_blank_lane_row("StLanes", "1"), "NBL": "1"},
    ])], ignore_index=True)
    link_file = tmp_path / "link.csv"
    lane_file = tmp_path / "lane.csv"

    generate_gmns_link(utdf_dict, str(link_file), net_unit="feet, mph")
    generate_gmns_lane(utdf_dict, str(lane_file), net_unit="feet, mph")

    links = pd.read_csv(link_file).set_index("link_id")
    assert links.loc[stop_link_id, "lanes"] == 4
    assert links.loc[stop_link_id, "total_lanes"] == 6
    assert bool(links.loc[stop_link_id, "is_turn_bay_link"]) == (stop_link_id == "2_1_bay")
    lanes = pd.read_csv(lane_file)
    left_lanes = lanes[(lanes["link_id"] == stop_link_id) & (lanes["type"] == "left")]
    assert left_lanes["lane_num"].tolist() == [-1, -2]
    assert left_lanes["is_added_turn_bay_lane"].tolist() == [False, True]


def test_utdf_to_gmns_writes_network_headers_for_empty_tables(tmp_path):
    utdf_dict = _build_turn_bay_utdf_dict()
    utdf_dict["network_nodes"] = {}
    utdf_dict["Links"] = utdf_dict["Links"].iloc[:0]
    utdf_dict["Lanes"] = utdf_dict["Lanes"].iloc[:0]
    net = UTDF2GMNS.__new__(UTDF2GMNS)
    net._utdf_filename = str(tmp_path / "UTDF.csv")
    net._utdf_dict = utdf_dict
    net.network_nodes = utdf_dict["network_nodes"]
    net.network_unit = "feet, mph"

    assert net.utdf_to_gmns(output_dir=str(tmp_path), incl_utdf=False)
    extensions = {"node": "INTID", "link": "length_m", "lane": "geometry", "movement": "ib_lane_indices"}
    for name, columns in NETWORK_TABLE_HEADERS.items():
        frame = pd.read_csv(tmp_path / f"{name}.csv")
        assert frame.empty
        official_columns = columns.split(",")
        assert list(frame.columns[:len(official_columns)]) == official_columns
        assert extensions[name] in frame.columns


def test_gmns_signal_control_uses_shared_controller_local_lanes(tmp_path):
    """GMNS signal.json source should match SUMO shared-controller mapping."""
    phase_rows = [
        {"RECORDNAME": "BRP", "INTID": "100", "D1": "11"},
        {"RECORDNAME": "MinGreen", "INTID": "100", "D1": "5"},
        {"RECORDNAME": "MaxGreen", "INTID": "100", "D1": "30"},
        {"RECORDNAME": "Yellow", "INTID": "100", "D1": "4"},
        {"RECORDNAME": "AllRed", "INTID": "100", "D1": "2"},
    ]
    lane_rows = []
    for record_name, movement_values in {
        "Up Node": {"NBT": "1"},
        "Dest Node": {"NBT": "3"},
        "Lanes": {"NBT": "1"},
        "Phase1": {"NBT": "1.0"},
    }.items():
        row = _blank_lane_row(record_name, "200")
        row.update(movement_values)
        lane_rows.append(row)

    net = UTDF2GMNS.__new__(UTDF2GMNS)
    net._utdf_dict = {
        "Phases": pd.DataFrame(phase_rows),
        "Lanes": pd.DataFrame(lane_rows),
        "Timeplans": pd.DataFrame([
            {"INTID": "100", "RECORDNAME": "Node 0", "DATA": "100"},
            {"INTID": "100", "RECORDNAME": "Node 1", "DATA": "200"},
        ]),
    }

    assert net.create_signal_control()
    assert net.network_signal_control["200"]["D1"]["MinGreen"] == "5"
    assert net.network_signal_control["200"]["D1"]["protected"] == ["NBT"]

    signal_file = tmp_path / "signal.json"
    with open(signal_file, "w", encoding="utf-8") as file:
        json.dump(net.network_signal_control, file)

    with open(signal_file, encoding="utf-8") as file:
        signal_control = json.load(file)
    assert all(isinstance(node_id, str) for node_id in signal_control)


def test_utdf_to_gmns_exports_six_linked_signal_tables(tmp_path):
    utdf_dict = _build_turn_bay_utdf_dict()
    utdf_dict["network_nodes"]["7"] = {"x_coord": -111.0, "y_coord": 33.02}
    link_rows = [
        {**_blank_link_row(record_name, node_id), "NB": value}
        for node_id, up_node_id in [("7", "3"), ("2", "7")]
        for record_name, value in {"Up ID": up_node_id, "Lanes": "1", "Distance": "1000", "Speed": "35"}.items()
    ]
    utdf_dict["Links"] = pd.concat([utdf_dict["Links"], pd.DataFrame(link_rows)], ignore_index=True)

    lanes = utdf_dict["Lanes"]
    lanes.loc[(lanes["INTID"] == "1") & (lanes["RECORDNAME"] == "numDetects"), "NBT"] = "2"
    signal_lane_cells = {
        "1": {
            "Phase1": {"NBT": "2", "NBL": "-1"},
            "PermPhase1": {"NBR": "6"},
            "Allow RTOR": {"NBR": "1"},
            "ExtendPhase": {"NBT": "2"},
            "DetectPhase1": {"NBR": "6", "NBT": "6"},
            "DetectPos1": {"NBR": "0", "NBT": "15"},
            "DetectSize1": {"NBR": "6", "NBT": "6"},
            "DetectType1": {"NBR": "3", "NBT": "1"},
            "DetectPos2": {"NBT": "200"},
        },
        "3": {"Phase1": {"SBT": "2"}},
        "7": {
            "Up Node": {"NBT": "3"},
            "Dest Node": {"NBT": "2"},
            "Lanes": {"NBT": "1"},
            "Phase1": {"NBT": "2"},
        },
    }
    lane_rows = [
        {**_blank_lane_row(record_name, node_id), **values}
        for node_id, records in signal_lane_cells.items()
        for record_name, values in records.items()
    ]
    utdf_dict["Lanes"] = pd.concat([lanes, pd.DataFrame(lane_rows)], ignore_index=True)
    utdf_dict["Phases"] = pd.DataFrame(
        [
            {"INTID": "100", "RECORDNAME": "BRP", "D2": "211", "D6": "121"},
            {"INTID": "100", "RECORDNAME": "MinGreen", "D2": "5", "D6": "6"},
            {"INTID": "100", "RECORDNAME": "MaxGreen", "D2": "25", "D6": "35"},
            {"INTID": "100", "RECORDNAME": "VehExt", "D2": "2.5", "D6": "3"},
            {"INTID": "100", "RECORDNAME": "Yellow", "D2": "3.2", "D6": "3"},
            {"INTID": "100", "RECORDNAME": "AllRed", "D2": "1.4", "D6": "2"},
            {"INTID": "100", "RECORDNAME": "Start", "D2": "20", "D6": "32"},
            {"INTID": "100", "RECORDNAME": "Walk", "D2": "7", "D6": ""},
            {"INTID": "100", "RECORDNAME": "DontWalk", "D2": "12", "D6": ""},
            {"INTID": "300", "RECORDNAME": "MaxGreen", "D2": "70", "D6": ""},
            {"INTID": "300", "RECORDNAME": "MinGreen", "D2": "10", "D6": ""},
            {"INTID": "300", "RECORDNAME": "BRP", "D2": "11", "D6": ""},
        ]
    )
    timeplan_cells = {
        "100": {
            "Control Type": "3",
            "Cycle Length": "90",
            "Node 0": "1",
            "Node 1": "3",
            "Reference Phase": "206",
            "Referenced To": "0",
            "Offset": "32",
        },
        "300": {
            "Control Type": "0",
            "Cycle Length": "90",
            "Node 0": "7",
            "Master": "1",
            "Reference Phase": "2",
            "Referenced To": "0",
            "Offset": "0",
        },
    }
    utdf_dict["Timeplans"] = pd.DataFrame(
        [
            {"INTID": node_id, "RECORDNAME": record_name, "DATA": value}
            for node_id, records in timeplan_cells.items()
            for record_name, value in records.items()
        ]
    )
    net = UTDF2GMNS.__new__(UTDF2GMNS)
    net._utdf_filename = str(tmp_path / "UTDF.csv")
    net._utdf_dict = utdf_dict
    net.network_nodes = utdf_dict["network_nodes"]
    net.network_unit = "feet, mph"

    assert net.utdf_to_gmns(output_dir=str(tmp_path), incl_utdf=False)
    assert not (tmp_path / "utdf_phases.csv").exists()

    tables = {
        name: pd.read_csv(tmp_path / f"{name}.csv", dtype=str, keep_default_na=False) for name in SIGNAL_TABLE_HEADERS
    }
    for name, table in tables.items():
        assert ",".join(table.columns) == SIGNAL_TABLE_HEADERS[name]
        assert table.iloc[:, 0].is_unique

    assert set(tables["signal_controller"]["controller_id"]) == {"100", "300"}
    plans = tables["signal_timing_plan"].set_index("controller_id")
    assert set(plans.index) == {"100", "300"}
    assert plans.loc["100", "time_day"] == "11111111_0000_2400"
    assert float(plans.loc["100", "cycle_length"]) == 90

    phases = tables["signal_timing_phase"].set_index("timing_phase_id")
    assert set(phases["timing_plan_id"]) == set(plans["timing_plan_id"])
    phase = phases.loc["100_D2"]
    assert (phase["ring"], phase["barrier"], phase["position"]) == ("1", "2", "1")
    assert tuple(
        float(phase[column])
        for column in (
            "min_green",
            "max_green",
            "extension",
            "clearance",
            "walk_time",
            "ped_clearance",
        )
    ) == (5, 25, 2.5, 4.6, 7, 12)
    assert float(phases.loc["300_D2", "min_green"]) == 70
    assert phases.loc["300_D2", "max_green"] == ""

    coordination = tables["signal_coordination"].set_index("controller_id")
    assert coordination.loc["100", "coord_contr_id"] == "300"
    assert coordination.loc["100", "coord_phase"] == "6"
    assert coordination.loc["100", "coord_ref_to"] == "begin_of_green"
    assert float(coordination.loc["100", "offset"]) == 32
    assert float(coordination.loc["300", "offset"]) == 0

    phase_movements = tables["signal_phase_mvmt"]
    movements = pd.read_csv(tmp_path / "movement.csv", dtype=str)
    assert set(phase_movements["mvmt_id"]) <= set(movements["mvmt_id"])
    assert set(phase_movements["link_id"]) == {""}
    assert set(phase_movements[["timing_phase_id", "mvmt_id", "protection"]].itertuples(index=False, name=None)) == {
        ("100_D2", "2_1_3_NBT", "protected"),
        ("100_D2", "1_3_7_SBT", "protected"),
        ("100_D6", "2_1_3_NBR", "permitted"),
        ("100_D6", "2_1_3_NBR", "rtor"),
        ("300_D2", "3_7_2_NBT", "protected"),
    }

    detectors = tables["signal_detector"].set_index("detector_id")
    assert set(detectors.index) == {"2_1_3_NBR_1", "2_1_3_NBT_1", "2_1_3_NBT_2"}
    assert set(detectors["controller_id"]) == {"100"}
    assert set(detectors["ref_node_id"]) == {"1"}
    assert detectors.loc["2_1_3_NBR_1", "start_lane"] == "4"
    assert detectors.loc["2_1_3_NBR_1", "end_lane"] == ""
    assert detectors.loc["2_1_3_NBR_1", "signal_phase_num"] == "6"
    assert detectors.loc["2_1_3_NBT_1", "signal_phase_num"] == "2"
    assert detectors.loc["2_1_3_NBT_1", "link_id"] == "2_1_bay"
    assert float(detectors.loc["2_1_3_NBT_1", "det_zone_lr"]) == 4.572
    assert detectors.loc["2_1_3_NBT_2", "link_id"] == "2_1"
    assert float(detectors.loc["2_1_3_NBT_2", "det_zone_lr"]) == 60.96
    for detector_id in ("2_1_3_NBT_1", "2_1_3_NBT_2"):
        assert (detectors.loc[detector_id, "start_lane"], detectors.loc[detector_id, "end_lane"]) == ("1", "3")
    exported_lanes = set(
        pd.read_csv(tmp_path / "lane.csv", dtype=str)[["link_id", "lane_num"]].itertuples(index=False, name=None)
    )
    assert set(detectors[["link_id", "start_lane"]].itertuples(index=False, name=None)) <= exported_lanes

    signal_json = (tmp_path / "signals.json").read_text(encoding="utf-8")
    assert signal_json == (tmp_path / "signal.json").read_text(encoding="utf-8")
    assert json.loads(signal_json) == net.network_signal_control


def test_utdf_to_gmns_writes_empty_signal_tables_when_no_signals_exist(tmp_path):
    utdf_dict = _build_turn_bay_utdf_dict()
    net = UTDF2GMNS.__new__(UTDF2GMNS)
    net._utdf_filename = str(tmp_path / "UTDF.csv")
    net._utdf_dict = utdf_dict
    net.network_nodes = utdf_dict["network_nodes"]
    net.network_unit = "feet, mph"
    (tmp_path / "signal_controller.csv").write_text("controller_id\nstale\n", encoding="utf-8")

    assert net.utdf_to_gmns(output_dir=str(tmp_path), incl_utdf=False)
    for name, header in SIGNAL_TABLE_HEADERS.items():
        assert (tmp_path / f"{name}.csv").read_text(encoding="utf-8").splitlines() == [header]
    for filename in ("signals.json", "signal.json"):
        assert json.loads((tmp_path / filename).read_text(encoding="utf-8")) == {}
