import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import numpy as np
import cv2
from pathlib import Path
from openvino import Core
import time


class DepthAnythingOpenVINONode(Node):

    def __init__(self):
        super().__init__('depth_anything_openvino_node')

        default_model_path = str(
            Path.home() / 'depth-anything-v3-ros2'
            / 'models'
            / 'DA3-SMALL.onnx'
        )
        self.declare_parameter('model_path', default_model_path)
        model_path = self.get_parameter('model_path').value

        self.get_logger().info('Loading OpenVINO model...')

        core = Core()
        model = core.read_model(model_path)

        self.compiled_model = core.compile_model(
            model,
            'CPU',
            {
                'INFERENCE_NUM_THREADS': '6',
                'PERFORMANCE_HINT': 'LATENCY'
            }
        )

        self.input_layer = self.compiled_model.input(0)
        self.output_layer = self.compiled_model.output(0)

        self.bridge = CvBridge()
        self.frame_count = 0
        self.inference_time_total = 0.0
        self.start_time = time.time()

        self.subscription = self.create_subscription(
            Image,
            '/camera/image_raw',
            self.image_callback,
            1
        )

        self.publisher = self.create_publisher(
            Image,
            '/depth/image_openvino',
            10
        )
        self.visual_publisher = self.create_publisher(
            Image,
            '/depth/image_view',
            10
        )
        self.get_logger().info(
            'Depth Anything V3 OpenVINO node is ready.'
        )

    def image_callback(self, msg):
        try:
            cv_image = self.bridge.imgmsg_to_cv2(
                msg,
                desired_encoding='rgb8'
            )

            image = cv2.resize(
                cv_image,
                (518, 518),
                interpolation=cv2.INTER_LINEAR
            )

            image = np.asarray(
                image,
                dtype=np.uint8
            )[None, ...]

            inference_start = time.perf_counter()

            result = self.compiled_model({
                self.input_layer: image
            })

            inference_time = time.perf_counter() - inference_start
            self.inference_time_total += inference_time

            depth = np.asarray(
                result[self.output_layer]
            ).squeeze().astype(np.float32)

            depth = cv2.resize(
                depth,
                (msg.width, msg.height),
                interpolation=cv2.INTER_LINEAR
            )

            depth_msg = self.bridge.cv2_to_imgmsg(
                depth,
                encoding='32FC1'
            )

            depth_msg.header = msg.header
            depth_view = cv2.normalize(
                depth, None, 0, 255, cv2.NORM_MINMAX
            ).astype(np.uint8)

            view_msg = self.bridge.cv2_to_imgmsg(
                depth_view, encoding='mono8'
            )
            view_msg.header = msg.header
            self.visual_publisher.publish(view_msg)
            if not depth_msg.header.frame_id:
                depth_msg.header.frame_id = 'camera_link'

            self.publisher.publish(depth_msg)

            self.frame_count += 1
            elapsed = time.time() - self.start_time

            if elapsed >= 10:
                fps = self.frame_count / elapsed
                avg_inference_ms = (
                    self.inference_time_total
                    / self.frame_count
                ) * 1000

                self.get_logger().info(
                    f'FPS: {fps:.2f} | '
                    f'Average inference: {avg_inference_ms:.1f} ms'
                )

                self.frame_count = 0
                self.inference_time_total = 0.0
                self.start_time = time.time()

        except Exception as error:
            self.get_logger().error(str(error))


def main(args=None):
    rclpy.init(args=args)
    node = DepthAnythingOpenVINONode()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
