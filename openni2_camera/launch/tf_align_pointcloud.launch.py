#!/usr/bin/env python3

# TF-based depth<->color alignment -> PointCloud2, modeled on the design
# described in anygrasp_ros's docs/rgbd_to_pointcloud.md:
#   https://github.com/CollaborativeRoboticsLab/anygrasp_ros/blob/main/docs/rgbd_to_pointcloud.md
#
# That doc describes a custom node that syncs raw color+depth, looks up the
# depth->color transform via tf2 once, and manually reprojects/packs a
# PointCloud2. Rather than reimplement that by hand, this launch file gets
# the same *behavior* - TF-driven depth->color reprojection producing a
# PointCloud2 - out of two existing, maintained depth_image_proc components:
#
#   depth_image_proc::RegisterNode
#     Looks up the transform between the depth image's frame_id and the
#     target (color) camera_info's frame_id via tf2 (at each image's
#     timestamp, not just once at startup) and reprojects the raw depth
#     image into the color camera's viewpoint/resolution. This is exactly
#     what consumes the real depth->color extrinsic that
#     OpenNI2Driver::publishExtrinsicsTf() now broadcasts on /tf_static
#     (see OpenNI2Device::getDepthToColorExtrinsic() and
#     src/quaternion-conversion.md for how that transform is built).
#
#   depth_image_proc::PointCloudXyzrgbNode
#     Fuses the now-registered depth image with the color image into an
#     xyzrgb PointCloud2.
#
# PRECONDITION: the camera driver must already be running (e.g. via
# camera_only.launch.py) with depth_registration:=false - i.e. publishing
# *raw*, unregistered depth on .../depth/image_raw in its own depth optical
# frame. If the driver's own depth_registration is left True, its depth
# stream is already device-internally reprojected into the color frame, and
# running RegisterNode on top of that would register it a second time,
# producing a wrong point cloud. This launch file does not start the driver
# itself - it only adds the registration + point-cloud composable nodes on
# top of whatever camera driver instance is already publishing the topics
# below, so it never opens the camera device a second time.
#
# Default topics consumed (namespace-relative):
#   depth/image_raw, depth/camera_info   - raw depth + its own intrinsics
#   color/image_raw, color/camera_info   - color image + its intrinsics
# Default topic produced:
#   depth_registered/points              - sensor_msgs/PointCloud2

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
    # this file doesn't start the driver or any static_transform_publisher.
    tf_prefix_param_name = "tf_prefix"
    tf_prefix_launch_arg = DeclareLaunchArgument(tf_prefix_param_name, default_value='')

    container = launch_ros.actions.ComposableNodeContainer(
            name='tf_align_pointcloud_container',
            namespace=namespace,
            package='rclcpp_components',
            executable='component_container',
            composable_node_descriptions=[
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

    return launch.LaunchDescription([
        namespace_launch_arg,
        tf_prefix_launch_arg,
        container,
    ])
