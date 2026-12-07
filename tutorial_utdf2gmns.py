# -*- coding:utf-8 -*-
##############################################################
# Created Date: Friday, June 23rd 2023
# Contact Info: luoxiangyong01@gmail.com
# Author/Copyright: Mr. Xiangyong Luo
##############################################################

import utdf2gmns as ug


if __name__ == "__main__":

    region_name = "bullhead, AZ"
    path_utdf = "datasets/data_bullhead_seg4/UTDF.csv"

    # Step 1: Initialize the UTDF2GMNS
    net = ug.UTDF2GMNS(utdf_filename=path_utdf, region_name=region_name, verbose=False)

    # Step 2: Geocode intersections from one known intersection coordinate.
    net.geocode_utdf_intersections()

    # If you want to geocode intersections from a single known intersection coordinate, you can use the following code:
    # single_coord = {
    #     "INTID": "39",
    #     "x_coord": -114.59807666698381,
    #     "y_coord": 35.02605198650903,
    # }
    # net.geocode_utdf_intersections(single_intersection_coord=single_coord)

    # Step 3: convert UTDF network to GMNS format (csv)
    net.utdf_to_gmns(incl_utdf=True)

    # Step 4 (optional): convert UTDF network to SUMO
    # Install SUMO and add its bin directory (which contains netconvert) to the
    # system PATH before uncommenting this step:
    # https://sumo.dlr.de/docs/Installing/index.html
    # net.utdf_to_sumo(
    #     sim_name="",
    #     show_warning_message=True,
    #     sim_duration=3600 * 3,
    #     flow_mode="network",
    # )

    # Step 5 (optional): visualize the network
    # visualize in matplotlib (png) and kepler.gl (html)
    # net_map = ug.plot_net_mpl(net, save_fig=True, fig_name="bullhead.png")
    # net_map = ug.plot_net_keplergl(net, save_fig=True, fig_name="bullhead.html")

    # Step 6 (optional, Windows/macOS only): visualize signalized intersections
    # with Sigma-X. Install desktop Microsoft Excel and the Sigma-X dependency
    # before uncommenting this step:
    # python -m pip install -e ".[sigma-x]"
    # net.utdf_to_gmns_signal_ints()
