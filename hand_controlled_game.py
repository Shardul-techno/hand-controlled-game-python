import cv2
import mediapipe as mp
import pyautogui
import time


MODEL_PATH = "hand_landmarker.task"


# ============================================================
# POINTING DETECTION SETTINGS
# ============================================================

# Higher value = finger must point more clearly left/right
POINTING_THRESHOLD = 0.08


# ============================================================
# REPEATED KEY PRESS SETTINGS
# ============================================================

# Same interval as your test:
# pyautogui.press(key)
# time.sleep(0.01)
KEY_PRESS_INTERVAL = 0.01

pyautogui.PAUSE = 0


# ============================================================
# KEYBOARD CONTROL
# ============================================================

CONTROL_KEYS = {
    "up",
    "down",
    "left",
    "right"
}

required_keys = set()

last_key_press_time = 0


def release_all_keys():
    """
    Clear all active controls and release any possibly held keys.
    """

    global required_keys

    required_keys = set()

    for key in CONTROL_KEYS:
        pyautogui.keyUp(key)


def set_required_keys(new_required_keys):
    """
    Store which keys should currently be repeated.
    """

    global required_keys

    required_keys = new_required_keys


def repeat_required_keys():
    """
    Repeatedly press all currently required keys.

    Equivalent to the test:

        while condition:
            pyautogui.press(key)
            time.sleep(0.01)

    but without blocking the webcam loop.
    """

    global last_key_press_time

    current_time = time.monotonic()

    if (
        current_time - last_key_press_time
        >= KEY_PRESS_INTERVAL
    ):

        for key in required_keys:
            pyautogui.press(key)

        last_key_press_time = current_time


# ============================================================
# FINGER DIRECTION DETECTION
# ============================================================

def get_pointing_direction(hand_landmarks):
    """
    Detect whether the index finger points left or right.

    Landmark 5 = base of index finger
    Landmark 8 = tip of index finger
    """

    index_base = hand_landmarks[5]
    index_tip = hand_landmarks[8]

    horizontal_difference = (
        index_tip.x - index_base.x
    )

    if horizontal_difference < -POINTING_THRESHOLD:
        return "LEFT"

    elif horizontal_difference > POINTING_THRESHOLD:
        return "RIGHT"

    return "NONE"


# ============================================================
# CENTRALIZED KEYBOARD CONTROL
# ============================================================

def update_keyboard_controls(
    controller_enabled,
    hand_count,
    pointing_direction
):
    """
    Final control priority:

    1. Controller disabled
       -> Send no input

    2. No hand detected
       -> Repeatedly press DOWN

    3. Hand detected, pointing left
       -> Repeatedly press UP + LEFT

    4. Hand detected, pointing right
       -> Repeatedly press UP + RIGHT

    5. Hand detected, no left/right pointing
       -> Repeatedly press UP
    """

    if not controller_enabled:

        new_required_keys = set()
        active_control = "NONE"

    elif hand_count == 0:

        new_required_keys = {"down"}
        active_control = "DOWN"

    elif pointing_direction == "LEFT":

        new_required_keys = {
            "up",
            "left"
        }

        active_control = "UP + LEFT"

    elif pointing_direction == "RIGHT":

        new_required_keys = {
            "up",
            "right"
        }

        active_control = "UP + RIGHT"

    else:

        new_required_keys = {"up"}
        active_control = "UP"

    set_required_keys(new_required_keys)

    return active_control


# ============================================================
# HAND LANDMARK DRAWING
# ============================================================

def draw_hand_landmarks(
    frame,
    hand_landmarks
):

    frame_height, frame_width, _ = frame.shape

    # Draw connections
    for connection in (
        mp.tasks.vision
        .HandLandmarksConnections
        .HAND_CONNECTIONS
    ):

        start_landmark = (
            hand_landmarks[
                connection.start
            ]
        )

        end_landmark = (
            hand_landmarks[
                connection.end
            ]
        )

        start_point = (
            int(
                start_landmark.x
                * frame_width
            ),
            int(
                start_landmark.y
                * frame_height
            )
        )

        end_point = (
            int(
                end_landmark.x
                * frame_width
            ),
            int(
                end_landmark.y
                * frame_height
            )
        )

        cv2.line(
            frame,
            start_point,
            end_point,
            (0, 255, 0),
            2
        )

    # Draw landmarks
    for landmark in hand_landmarks:

        point = (
            int(
                landmark.x
                * frame_width
            ),
            int(
                landmark.y
                * frame_height
            )
        )

        cv2.circle(
            frame,
            point,
            4,
            (0, 0, 255),
            -1
        )


# ============================================================
# MAIN PROGRAM
# ============================================================

def main():

    cap = None

    try:

        cap = cv2.VideoCapture(0)

        if not cap.isOpened():

            raise RuntimeError(
                "Could not open webcam."
            )

        base_options = mp.tasks.BaseOptions(
            model_asset_path=MODEL_PATH
        )

        options = (
            mp.tasks.vision
            .HandLandmarkerOptions(
                base_options=base_options,

                running_mode=(
                    mp.tasks.vision
                    .RunningMode.VIDEO
                ),

                num_hands=1
            )
        )

        controller_enabled = False

        print("Controls:")
        print("E = Enable/Disable controller")
        print("Q = Quit")

        with (
            mp.tasks.vision.HandLandmarker
            .create_from_options(options)
        ) as landmarker:

            while True:

                success, frame = cap.read()

                if not success:

                    release_all_keys()

                    raise RuntimeError(
                        "Webcam stopped working."
                    )

                # Mirror webcam preview
                frame = cv2.flip(
                    frame,
                    1
                )

                hand_count = 0
                pointing_direction = "NONE"


                # ================================================
                # HAND DETECTION
                # ================================================

                if controller_enabled:

                    rgb_frame = cv2.cvtColor(
                        frame,
                        cv2.COLOR_BGR2RGB
                    )

                    mp_image = mp.Image(
                        image_format=(
                            mp.ImageFormat.SRGB
                        ),
                        data=rgb_frame
                    )

                    timestamp_ms = int(
                        time.monotonic()
                        * 1000
                    )

                    result = (
                        landmarker
                        .detect_for_video(
                            mp_image,
                            timestamp_ms
                        )
                    )

                    hand_count = len(
                        result.hand_landmarks
                    )


                    # ============================================
                    # PROCESS DETECTED HAND
                    # ============================================

                    if hand_count > 0:

                        hand_landmarks = (
                            result.hand_landmarks[0]
                        )

                        draw_hand_landmarks(
                            frame,
                            hand_landmarks
                        )

                        pointing_direction = (
                            get_pointing_direction(
                                hand_landmarks
                            )
                        )


                        # Draw index fingertip
                        index_tip = (
                            hand_landmarks[8]
                        )

                        frame_height, frame_width, _ = (
                            frame.shape
                        )

                        index_tip_position = (
                            int(
                                index_tip.x
                                * frame_width
                            ),
                            int(
                                index_tip.y
                                * frame_height
                            )
                        )

                        cv2.circle(
                            frame,
                            index_tip_position,
                            12,
                            (0, 255, 255),
                            -1
                        )


                # ================================================
                # KEYBOARD CONTROL
                # ================================================

                active_control = (
                    update_keyboard_controls(
                        controller_enabled,
                        hand_count,
                        pointing_direction
                    )
                )

                # Repeat active keys just like the test loop
                repeat_required_keys()


                # ================================================
                # CONTROLLER DISPLAY
                # ================================================

                if controller_enabled:

                    state_text = "CONTROLLER: ON"

                    state_color = (
                        0,
                        255,
                        0
                    )

                else:

                    state_text = "CONTROLLER: OFF"

                    state_color = (
                        0,
                        0,
                        255
                    )


                cv2.putText(
                    frame,
                    state_text,
                    (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    state_color,
                    2
                )


                if controller_enabled:

                    cv2.putText(
                        frame,
                        f"HANDS: {hand_count}",
                        (20, 75),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.65,
                        (255, 255, 255),
                        2
                    )

                    cv2.putText(
                        frame,
                        (
                            "POINTING: "
                            f"{pointing_direction}"
                        ),
                        (20, 105),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.65,
                        (0, 255, 255),
                        2
                    )

                    cv2.putText(
                        frame,
                        (
                            "ACTIVE CONTROL: "
                            f"{active_control}"
                        ),
                        (20, 135),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.65,
                        (255, 255, 0),
                        2
                    )


                # ================================================
                # SHOW PREVIEW
                # ================================================

                cv2.imshow(
                    "Hand Gesture Game Controller",
                    frame
                )

                key = (
                    cv2.waitKey(1)
                    & 0xFF
                )


                # Enable / disable controller
                if key == ord("e"):

                    controller_enabled = (
                        not controller_enabled
                    )

                    if not controller_enabled:
                        release_all_keys()


                # Quit
                elif key == ord("q"):

                    break


    except Exception as error:

        print(
            f"Program error: {error}"
        )

        raise


    finally:

        release_all_keys()

        if cap is not None:
            cap.release()

        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()