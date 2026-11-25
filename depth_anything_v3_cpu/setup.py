from setuptools import setup

package_name = 'depth_anything_v3_cpu'

setup(
    name=package_name,
    version='0.0.1',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
         ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='sima',
    maintainer_email='user@example.com',
    description='Depth Anything V3 ROS 2 CPU Node',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'depth_node_openvino = depth_anything_v3_cpu.depth_node_openvino:main',
        ],
    },
)
