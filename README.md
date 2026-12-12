# Task 4 — Face Detection with ROS 2 Image Topics and Custom Messages

A ROS 2 (Python / `rclpy`) workspace that publishes an image stream, detects faces with OpenCV,
and publishes both an annotated image and a custom bounding-box message.

## Packages

| Package | Type | What it does |
|---|---|---|
| `task4_interfaces` | `ament_cmake` | Custom messages `BBox.msg` (`float64 x, y, w, h`) and `BBoxArray.msg` (`BBox[] boxes`) |
| `task4_pkg` | `ament_python` | `image_publisher` and `detection` nodes, plus the Haar cascade file |
| `task4_bringup` | `ament_cmake` | Launch file that starts both nodes together |

## Topics

| Topic | Type | Direction |
|---|---|---|
| `/image_raw` | `sensor_msgs/Image` | published by `image_publisher`, consumed by `detection` |
| `/image_with_detection` | `sensor_msgs/Image` | published by `detection` (annotated frame) |
| `/raw_detection` | `task4_interfaces/BBoxArray` | published by `detection` (bounding boxes) |

## Requirements

- ROS 2 Humble (or newer)
- `python3-opencv`
- `cv_bridge`
- `ament_index_python`

```bash
sudo apt install python3-opencv ros-humble-cv-bridge
```

## Build

```bash
mkdir -p ~/task4_ws/src
cp -r task4_interfaces task4_pkg task4_bringup ~/task4_ws/src/
cd ~/task4_ws
colcon build --symlink-install
source install/setup.bash
```

## Run

Both nodes at once, with the launch file:

```bash
ros2 launch task4_bringup Task4.launch.xml
```

Or one per terminal (remember to `source install/setup.bash` in each):

```bash
ros2 run task4_pkg image_publisher
```

```bash
ros2 run task4_pkg detection
```

## Verify the output

```bash
ros2 run rqt_image_view rqt_image_view
```

Pick `/image_with_detection` in the topic drop-down: faces are outlined with green boxes.

```bash
ros2 topic echo /raw_detection
```

Each message carries one `BBox` per detected face with `x`, `y`, `w`, `h` in pixels.

## How it works

- `image_publisher` opens the webcam (`cv2.VideoCapture(0)`), reads a frame every 1/30 s, converts it
  to a `sensor_msgs/Image` with `cv_bridge` and publishes it on `/image_raw`. It also opens a local
  preview window; press **Esc** to quit.
- `detection` subscribes to `/image_raw`, converts the frame to grayscale, runs the OpenCV Haar
  cascade (`haarcascade_frontalface_default.xml`, installed into the package share directory),
  draws a rectangle per face, and publishes the annotated frame on `/image_with_detection` and a
  `BBoxArray` on `/raw_detection`.

## Switching to a video file

In `task4_pkg/task4_pkg/image_publisher.py`, replace

```python
self.cam = cv.VideoCapture(0)
```

with the path to a video:

```python
self.cam = cv.VideoCapture('/path/to/face.mp4')
```

## Notes and limitations

- The webcam must be index `0`; change the index if you have more than one camera.
- `image_publisher` also subscribes to `/raw_detection` so its preview window can draw the boxes.
  The annotated topic `/image_with_detection` is published by `detection` as the assignment requires,
  so this subscription is optional and can be removed if you only use `rqt_image_view`.
- No `geometry_msgs/Pose` bonus is implemented.

## Result
![Detection Result](result.png)
