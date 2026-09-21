#!/usr/bin/env python3

# STAND-IN for a real robot description (URDF/xacro) - NOT part of the
# camera driver itself.
#
# openni2_camera (like realsense-ros's rs_launch.py - see base_frame_id/
# publish_tf there) only ever publishes tf *between its own sensors*
# (color<->depth<->IR, via OpenNI2Driver::publishExtrinsicsTf() and the
# real factory-calibrated extrinsic on /tf_static). Neither this package
# nor any other camera driver publishes where the camera sits on a robot -
# that's mounting-specific to whatever robot/rig you bolt the camera to,
# and normally comes from that robot's own URDF via robot_state_publisher,
# not from the camera package.
#
# This file exists only as a quick, no-URDF-yet way to get a normal Z-up
# reference frame for RViz (so its Grid display renders as an actual floor
# instead of sliced sideways through an optical frame - see
# camera_with_tf_cloud.launch.py's git history for that story) while testing
# on this project's wheeled robot. Once a real URDF exists for that robot,
# delete this file and let robot_state_publisher provide
# base_link -> ... -> <namespace>_color_optical_frame instead - with the
# camera's *actual* CAD-measured height and tilt, not a hand-tuned guess.
#
# Publishes exactly one static transform:
#   <namespace>_link -> <namespace>_color_optical_frame
# (REP-103 physical->optical rotation, plus camera_height along _link's own
# +Z/up axis so _link's origin sits at floor level rather than coincident
# with the camera). color_optical_frame is the root of the tf tree
# published by the driver itself (the real depth<->color extrinsic only
# goes color_optical_frame -> depth_optical_frame), so this can't conflict
# with anything - it just gives that root frame a parent.
#
# Usage: launch alongside camera_with_tf_cloud.launch.py (or
# camera_with_cloud.launch.py), then in RViz set Fixed Frame to
# <namespace>_link for a normal Z-up Grid/floor. Tune camera_height
# visually until the Grid actually sits at your real floor:
#   ros2 launch openni2_camera example_robot_camera_mount.launch.py camera_height:=1.2

import launch
import launch_ros.actions
from launch.substitutions import LaunchConfiguration
from launch.actions import DeclareLaunchArgument


def generate_launch_description():

    namespace_param_name = "namespace"
    namespace = LaunchConfiguration(namespace_param_name)
    namespace_launch_arg = DeclareLaunchArgument(namespace_param_name, default_value='camera')

    # How high the camera is physically mounted above the real floor, in
    # meters - a rig/installation fact with no source in any OpenNI2
    # calibration data. Default of 1.0m is tuned for this project's wheeled
    # robot mount; override at launch time for a different rig.
    camera_height_param_name = "camera_height"
    camera_height = LaunchConfiguration(camera_height_param_name)
    camera_height_launch_arg = DeclareLaunchArgument(camera_height_param_name, default_value='1.0')

    link_to_color_optical_tf = launch_ros.actions.Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        output='screen',
        arguments=["--frame-id", [namespace, "_link"],
                   "--child-frame-id", [namespace, "_color_optical_frame"],
                   "--z", camera_height,
                   "--roll", "-1.5707963267948966", "--yaw", "-1.5707963267948966"],
    )

    return launch.LaunchDescription([
        namespace_launch_arg,
        camera_height_launch_arg,
        link_to_color_optical_tf,
    ])
