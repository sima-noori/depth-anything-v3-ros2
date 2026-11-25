import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2


class CameraPublisher(Node):

    def __init__(self):
        super().__init__('camera_publisher')

        self.publisher = self.create_publisher(
            Image, '/camera/image_raw', 10
        )

        self.bridge = CvBridge()
        self.camera = cv2.VideoCapture('/dev/video0', cv2.CAP_V4L2)

        self.camera.set(
            cv2.CAP_PROP_FOURCC,
            cv2.VideoWriter_fourcc(*'MJPG')
        )
        self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

        if not self.camera.isOpened():
            raise RuntimeError('Cannot open camera')

        self.get_logger().info(
            f"Camera resolution: {self.camera.get(3)}x{self.camera.get(4)}"
        )

        self.timer = self.create_timer(0.1, self.publish_frame)
        self.get_logger().info('Camera publisher started')

    def publish_frame(self):
        ret, frame = self.camera.read()

        if not ret:
            self.get_logger().warning('Cannot receive frame')
            return

        msg = self.bridge.cv2_to_imgmsg(frame, encoding='bgr8')
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = 'camera_link'
        self.publisher.publish(msg)


def main(args=None):
    rclpy.init(args=args)
    node = CameraPublisher()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.camera.release()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
