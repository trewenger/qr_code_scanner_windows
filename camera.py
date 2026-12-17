import cv2
from cv2_enumerate_cameras import enumerate_cameras
from config import Config
from qr_codes import decode

def list_cameras():
    return [c.name for c in enumerate_cameras(cv2.CAP_MSMF)]

def get_camera_id(camera_name:str=Config.CAMERA_NAME):
    """ returns a camera's index within the current windows system. """
    for camera in enumerate_cameras(cv2.CAP_MSMF):
        if camera.name == camera_name:
            return camera.index
    Exception("No camera by this name is found.")

def draw_on_frame(opencv_frame=None, text:str="", np_arr_box_coords:object={}) -> object:
    """ 
    Draws a wire frame around an object in frame with the provided coordiantes as a np array. 
    coordinates need to be clockwise starting from the top left corner: TL, TR, BR, BL.
    Also adds the decoded text right above the drawn border.
    Drawing styles are controlled from the config.
    """

    # guard against empty input
    if opencv_frame is None:
        return
    
    # draw the outline on the frame if provided, uses numpy array
    if np_arr_box_coords is not None and np_arr_box_coords.size > 0:
        cv2.polylines(opencv_frame, [np_arr_box_coords], 
                    isClosed=True, 
                    color=Config.QR_OUTLINE_COLOR, 
                    thickness=Config.QR_OUTLINE_THICKNESS,
                    lineType=8
                    )
    
    # place text on the frame if provided
    if text:
        cv2.putText(
            opencv_frame, 
            text, 
            org = (np_arr_box_coords[0][0], np_arr_box_coords[0][1] - 10),  # the starting location
            fontFace=cv2.FONT_HERSHEY_SIMPLEX, 
            fontScale=Config.QR_TEXT_FONT_SCALE, 
            color=Config.QR_TEXT_COLOR, 
            thickness=Config.QR_OUTLINE_THICKNESS
        )

    return opencv_frame

def generate_frames():
    device_index = get_camera_id()
    camera = cv2.VideoCapture(device_index)

    try:
        while True:
            success, frame = camera.read()

            if not success:
                break
            else:
                # convert the frame to grey for faster qr processing
                # grey_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

                # scan the bytes from cv2 for QR codes
                qr_code = decode(frame)
                text, corners = qr_code.get("value"), qr_code.get("corners")

                # draw on the frame with the values from the decoder
                frame = draw_on_frame(frame, text, corners)

                # Encode the frame with the qr code box in JPEG format
                ret, buffer = cv2.imencode('.jpg', frame)
                if not ret:
                    continue

                frame_bytes = buffer.tobytes()

                # Yield the output frame in the byte format required for MJPEG
                yield (b'--frame\r\n'
                    b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
    finally:
        if camera: camera.release()
