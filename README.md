# HAND GESTURE GAME CONTROLLER:

A webcam-based game controller that uses simple hand gestures to control a game.
The project detects a hand in real time and converts hand presence and finger direction into keyboard controls.

## Controls
| Hand Gesture                | Game Control      |
| --------------------------- | ----------------- |
| No hand detected            | Down              |
| Hand detected               | Up                |
| Index finger pointing left  | Up + Left         |
| Index finger pointing right | Up + Right        |
| Controller disabled         | No keyboard input |

## Features
* Real-time hand detection using a webcam
* Simple left and right steering
* Automatic Up control when a hand is detected
* Automatic Down control when no hand is detected
* Global keyboard input for controlling the active game window
* Key-state tracking to reduce stuck keys
* Live webcam preview
* Display of the detected gesture and active control
* Controller enable and disable option

## Technologies Used

### Python
Python is the main programming language used to build the project.

### OpenCV
OpenCV is used for:
* Detecting the hand and the directions they point in
* Capturing video from the webcam
* Processing camera frames
* Drawing hand landmarks
* Displaying controller information
* Showing the live preview window

### MediaPipe
MediaPipe is used for real-time hand landmark detection.
The project uses the MediaPipe Hand Landmarker to detect important points on the hand, including the base and tip of the index finger.
These landmarks are used to determine whether the finger is pointing left or right.

### PyAutoGUI
PyAutoGUI is used to send keyboard controls to the active game window.

## Project Structure
hand controlled game/
├── hand_controlled_game.py
├── hand_landmarker.task
├── .gitignore
├── requirements.txt
└── README.md


### `hand_controlled_game.py`
Contains the main program, including:
* Webcam handling
* Hand detection
* Finger direction detection
* Keyboard control
* Key-state management
* Controller enable and disable logic
* Live OpenCV preview

### `hand_landmarker.task`
The MediaPipe model used to detect hands.
The program expects this file to be in the same folder as `hand_controlled_game.py`.

### `requirements.txt`
Contains the external Python libraries required to run the project.

## How It Works
### Hand Presence Detection
When no hand is visible to the webcam, the program holds the Down key.
When a hand is detected, the program holds the Up key.

### Finger Direction Detection
The project uses two MediaPipe landmarks:
* Landmark 5: Base of the index finger
* Landmark 8: Tip of the index finger
The horizontal position of the fingertip is compared with the base of the finger.
If the fingertip is far enough to the left, the program detects a left-pointing gesture.
If the fingertip is far enough to the right, the program detects a right-pointing gesture.
A threshold is used to prevent small movements from accidentally activating steering.

### Keyboard State Management
The program keeps track of which keys are currently held.
Instead of repeatedly pressing the same keys every camera frame, it:
1. Releases keys that are no longer required.
2. Keeps required keys held.
3. Presses only newly required keys.

This makes the controls smoother and helps reduce the chance of keys getting stuck.

## Installation
### 1. Clone or Download the Project
Download the project and open its folder in VS Code.

### 2. Install all the libraries if not installed
```powershell
python install -r requirements.txt
```

## Running the Project
Make sure `hand_controlled_game.py`, `hand_landmarker.task`, and `requirements.txt` are present in the project folder.

## Using the Controller
1. Start the Python program.
2. Open the game.
3. Press `E` to enable the controller.
4. Make the game the active window.
5. Use hand presence and finger direction to control the game.
6. Press `E` again to disable the controller.
7. Press `Q` to quit the program.

## Global Controls
The controller continues detecting hand gestures while the game window is active.
Keyboard controls are sent to the currently active window. After enabling the controller, select the game window so it can receive the controls.
If the game is running as Administrator, the Python program may also need matching permissions.

## Requirements
* Python 3
* Windows
* Webcam
* MediaPipe hand model
* A game that accepts simulated keyboard input

## Current Limitations
* The controller currently detects one hand.
* Steering depends on the horizontal direction of the index finger.
* The game window must be active to receive keyboard input.
* Pointing sensitivity may need adjustment depending on the camera position.
* Some games may reject simulated keyboard input.

## Possible Future Improvements
* Steering smoothing
* Gesture confirmation delay
* Adjustable pointing sensitivity
* Automatic calibration
* Configurable key bindings
* Additional gestures