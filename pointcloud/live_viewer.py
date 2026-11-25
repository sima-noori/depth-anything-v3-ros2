import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
import numpy as np

class LiveViewer(Node):
    def __init__(self):
        super().__init__('live_depth_viewer')
        self.bridge = CvBridge()
        self.camera = None
        self.depth = None

        self.create_subscription(
            Image, '/camera/image_raw', self.camera_callback, 1)
        self.create_subscription(
            Image, '/depth/image_openvino', self.depth_callback, 1)

        self.get_logger().info('Live viewer ready.')

    def camera_callback(self, msg):
        self.camera = self.bridge.imgmsg_to_cv2(msg, 'bgr8')

    def depth_callback(self, msg):
        self.depth = self.bridge.imgmsg_to_cv2(msg, '32FC1')

    def show(self):
        if self.camera is None or self.depth is None:
            return

        camera = self.camera.copy()
        depth = self.depth.copy()

        valid = np.isfinite(depth)
        if np.any(valid):
            low, high = np.percentile(depth[valid], [2, 98])
            normalized = np.zeros(depth.shape, dtype=np.uint8)
            if high > low:
                normalized[valid] = np.clip(
                    (depth[valid] - low) * 255 / (high - low),
                    0, 255
                ).astype(np.uint8)

            colored = cv2.applyColorMap(
                normalized, cv2.COLORMAP_TURBO)
        else:
            colored = np.zeros_like(camera)

        if colored.shape[:2] != camera.shape[:2]:
            colored = cv2.resize(
                colored, (camera.shape[1], camera.shape[0]))

        camera = cv2.resize(camera, None, fx=0.65, fy=0.65, interpolation=cv2.INTER_AREA)
        colored = cv2.resize(colored, None, fx=0.65, fy=0.65, interpolation=cv2.INTER_AREA)
        combined = np.vstack((camera, colored))

        cv2.putText(combined, 'LIVE CAMERA', (15, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255,255,255), 2)
        cv2.putText(combined, 'DEPTH MAP', (15, camera.shape[0]+30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255,255,255), 2)

        cv2.imshow('Depth Anything V3 - Live Demo', combined)

def main():
    rclpy.init()
    node = LiveViewer()
    try:
        while rclpy.ok():
            rclpy.spin_once(node, timeout_sec=0.02)
            node.show()
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
    except KeyboardInterrupt:
        pass
    finally:
        cv2.destroyAllWindows()
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
