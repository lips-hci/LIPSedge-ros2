#!/usr/bin/env python3

# Single-terminal version: starts the camera driver AND the TF-based
# depth<->color alignment pipeline together, mirroring
# camera_with_cloud.launch.py's structure but using
# depth_image_proc::RegisterNode (TF-driven reprojection) instead of the
# driver's own device-internal depth_registration.
#
# Modeled on the design described in anygrasp_ros's
# docs/rgbd_to_pointcloud.md:
#   https://github.com/CollaborativeRoboticsLab/anygrasp_ros/blob/main/docs/rgbd_to_pointcloud.md
#
#   depth_image_proc::RegisterNode
#     Looks up the transform between the depth image's frame_id and the
#     target (color) camera_info's frame_id via tf2 (at each image's
#     timestamp, not just once at startup) and reprojects the raw depth
#     image into the color camera's viewpoint/resolution. This is exactly
#     what consumes the real depth->color extrinsic that
#     OpenNI2Driver::publishExtrinsicsTf() broadcasts on /tf_static (see
#     OpenNI2Device::getDepthToColorExtrinsic() and
#     src/quaternion-conversion.md for how that transform is built).
#
#   depth_image_proc::PointCloudXyzrgbNode
#     Fuses the now-registered depth image with the color image into an
#     xyzrgb PointCloud2.
#
# IMPORTANT: the driver is started here with depth_registration:=False -
# i.e. it publishes *raw*, unregistered depth in its own depth optical
# frame, and RegisterNode does the one-and-only reprojection into the color
# frame using the real tf2 extrinsic. Do not set depth_registration:=True
# here - the depth stream would then already be device-internally
# reprojected into the color frame, and RegisterNode would register it a
# second time, producing a wrong point cloud. (For device-internal
# registration instead of TF-based, use camera_with_cloud.launch.py.)
#
# NOTE: unlike camera_with_cloud.launch.py, this file does not include
# tfs.launch.py. That file publishes generic hardcoded placeholder offsets
# for the depth<->color relationship (see its own header comment), which
# would otherwise sit alongside the real, calibrated extrinsic this driver
# now broadcasts itself - redundant at best, and a potential tf
# multi-parent conflict at worst if the frame names end up matching.
# (tfs.launch.py also can't just be reused as-is here even for its rotation
# edges: it names the color chain "_rgb_frame"/"_rgb_optical_frame", not
# "_color_optical_frame" like this driver's color_frame_id parameter below,
# and its tf_prefix substitution bakes in a stray leading "/" - so its
# frames never actually attach to this driver's real data.)
#
# color_optical_frame is otherwise the root of the whole tf tree here (the
# real extrinsic edge only goes color_optical_frame -> depth_optical_frame),
# which forces RViz's Fixed Frame to be an optical frame (X-right/Y-down/
# Z-forward) - so e.g. the default Grid display renders sideways instead of
# as a floor. The static_transform_publisher below gives color_optical_frame
# exactly one parent, a normal Z-up "<namespace>_link" frame, using the same
# REP-103 physical->optical rotation tfs.launch.py uses (rotation only, zero
# translation - color_optical_frame has no other parent, so this can't
# conflict with anything).
#
# Default topic produced:
#   depth_registered/points   - sensor_msgs/PointCloud2

import launch
import launch_ros.actions
import launch_ros.descriptions
from launch.substitutions import LaunchConfiguration
from launch.actions import DeclareLaunchArgument


def generate_launch_description():

    namespace_param_name = "namespace"
    namespace = LaunchConfiguration(namespace_param_name)
    namespace_launch_arg = DeclareLaunchArgument(namespace_param_name, default_value='camera')

    # Reserved for interface consistency with the other launch files in this
    # package (tfs.launch.py, camera_with_cloud.launch.py) - unused here since
    # this file doesn't include tfs.launch.py (see header comment above).
    tf_prefix_param_name = "tf_prefix"
    tf_prefix_launch_arg = DeclareLaunchArgument(tf_prefix_param_name, default_value='')

    # How high the camera is physically mounted above the real floor, in
    # meters - this is a rig/installation fact with no source in any OpenNI2
    # calibration data, so there's no correct default; 0.0 just reproduces
    # the old behavior (camera_link coincident with the camera, no floor
    # reference). Override at launch time and tune visually in RViz until
    # the Grid display (Fixed Frame: <namespace>_link) actually sits at
    # floor level, e.g.:
    #   ros2 launch openni2_camera camera_with_tf_cloud.launch.py camera_height:=1.2
    camera_height_param_name = "camera_height"
    camera_height = LaunchConfiguration(camera_height_param_name)
    camera_height_launch_arg = DeclareLaunchArgument(camera_height_param_name, default_value='0.0')

    container = launch_ros.actions.ComposableNodeContainer(
            name='container',
            namespace=namespace,
            package='rclcpp_components',
            executable='component_container',
            composable_node_descriptions=[
                # Driver - raw (unregistered) depth, so RegisterNode below can
                # do the one real, TF-based reprojection into the color frame.
                launch_ros.descriptions.ComposableNode(
                    package='openni2_camera',
                    plugin='openni2_wrapper::OpenNI2Driver',
                    name='driver',
                    namespace=namespace,
                    parameters=[{'depth_registration': False},
                                {'use_device_time': True},
                                ## Color: Uncomment below to setup Color video mode.
                                #{'color_width':  640},
                                #{'color_height':  480},
                                #{'color_fps': 30},
                                #{'color_pixel_format': 'rgb888'},
                                {'color_frame_id': [namespace,"_color_optical_frame"]},
                                ## Depth: Uncomment below to setup Depth video mode.
                                #{'depth_width':  640},
                                #{'depth_height':  480},
                                #{'depth_fps': 30},
                                #{'depth_pixel_format': 'depth_1mm'},
                                {'depth_frame_id': [namespace,"_depth_optical_frame"]},
                                ## IR: Uncomment below to setup IR video mode.
                                #{'ir_width':  640},
                                #{'ir_height':  480},
                                #{'ir_fps': 30},
                                #{'ir_pixel_format': 'gray8'},
                                {'ir_frame_id': [namespace,"_ir_optical_frame"]},],
                ),
                # TF-based depth->color registration (raw depth -> registered
                # depth, reprojected into the color camera's frame/resolution
                # using the real extrinsic on /tf_static).
                launch_ros.descriptions.ComposableNode(
                    package='depth_image_proc',
                    plugin='depth_image_proc::RegisterNode',
                    name='register_depth_to_color',
                    namespace=namespace,
                    remappings=[('depth/image_rect', 'depth/image_raw'),
                                ('depth/camera_info', 'depth/camera_info'),
                                ('rgb/camera_info', 'color/camera_info'),
                                ('depth_registered/image_rect', 'depth_registered/image_rect'),
                                ('depth_registered/camera_info', 'depth_registered/camera_info')],
                ),
                # Fuse the now-registered depth with color into an xyzrgb cloud.
                launch_ros.descriptions.ComposableNode(
                    package='depth_image_proc',
                    plugin='depth_image_proc::PointCloudXyzrgbNode',
                    name='points_xyzrgb',
                    namespace=namespace,
                    parameters=[{'queue_size': 10}],
                    remappings=[('rgb/image_rect_color', 'color/image_raw'),
                                ('rgb/camera_info', 'color/camera_info'),
                                ('depth_registered/image_rect', 'depth_registered/image_rect'),
                                ('points', 'depth_registered/points')],
                ),
            ],
            output='screen',
    )

    # Gives color_optical_frame a normal Z-up parent frame (see NOTE above) -
    # REP-103 physical->optical rotation, plus camera_height along _link's
    # own +Z (up) axis so _link's origin sits at floor level rather than
    # coincident with the camera (camera_height:=0.0 reproduces the old,
    # coincident-with-camera behavior).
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
        tf_prefix_launch_arg,
        camera_height_launch_arg,
        container,
        link_to_color_optical_tf,
    ])
