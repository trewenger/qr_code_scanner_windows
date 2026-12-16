import cv2
from cv2_enumerate_cameras import enumerate_cameras
from pyzbar.pyzbar import decode, ZBarSymbol
from config import Config

def list_cameras():
    return [c.name for c in enumerate_cameras(cv2.CAP_MSMF)]

def get_camera_id(camera_name:str=Config.CAMERA_NAME):
    """ returns a camera's index within the current windows system. """
    for camera in enumerate_cameras(cv2.CAP_MSMF):
        if camera.name == camera_name:
            return camera.index
    Exception("No camera by this name is found.")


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
                grey_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                # scan the bytes from cv2 for QR codes
                qr_codes = decode(grey_frame, symbols=[ZBarSymbol.QRCODE])
                # draw a box around the QR code
                for qr in qr_codes:
                    qr_data = qr.data.decode("utf-8")
                    x, y, w, h = qr.rect
                    cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
                    cv2.putText(frame, qr_data, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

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
