import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image, PointCloud2, PointField
from sensor_msgs_py import point_cloud2
from cv_bridge import CvBridge
import numpy as np
import struct

class DepthToCloud(Node):
    def __init__(self):
        super().__init__('depth_to_cloud')
        self.bridge = CvBridge()
        self.color = None

        self.create_subscription(
            Image, '/camera/image_raw', self.color_callback, 1)
        self.create_subscription(
            Image, '/depth/image_openvino', self.depth_callback, 1)

        self.pub = self.create_publisher(PointCloud2, '/depth/points', 1)

        self.fx = 470.4554
        self.fy = 455.8247
        self.cx = 315.5253
        self.cy = 264.0300

        self.fields = [
            PointField(name='x', offset=0, datatype=PointField.FLOAT32, count=1),
            PointField(name='y', offset=4, datatype=PointField.FLOAT32, count=1),
            PointField(name='z', offset=8, datatype=PointField.FLOAT32, count=1),
            PointField(name='rgb', offset=12, datatype=PointField.FLOAT32, count=1)
        ]

        self.get_logger().info('RGB PointCloud node ready.')

    def color_callback(self, msg):
        self.color = self.bridge.imgmsg_to_cv2(msg, 'rgb8')

    def depth_callback(self, msg):
        if self.color is None:
            return

        depth = self.bridge.imgmsg_to_cv2(msg, '32FC1')
        color = self.color

        if depth.shape[:2] != color.shape[:2]:
            return

        h, w = depth.shape
        step = 3
        v, u = np.mgrid[0:h:step, 0:w:step]
        z = depth[::step, ::step]
        rgb = color[::step, ::step]

        valid = np.isfinite(z) & (z > 0)
        points = []

        for yy, xx, zz, pixel in zip(v[valid], u[valid], z[valid], rgb[valid]):
            x3 = (xx - self.cx) * zz / self.fx
            y3 = (yy - self.cy) * zz / self.fy

            r, g, b = map(int, pixel)
            rgb_uint = (r << 16) | (g << 8) | b
            rgb_float = struct.unpack('f', struct.pack('I', rgb_uint))[0]

            points.append((float(x3), float(y3), float(zz), rgb_float))

        cloud = point_cloud2.create_cloud(msg.header, self.fields, points)
        self.pub.publish(cloud)

def main():
    rclpy.init()
    node = DepthToCloud()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
