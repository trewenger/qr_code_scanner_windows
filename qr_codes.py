from pyzbar.pyzbar import decode, ZBarSymbol        # lightweight and fast, but less effective QR code detection library
import zxingcpp                                     # more effective QR code detection library
import numpy as np

def decode(opencv_frame=None) -> object:
    """  
    Decodes with the zxingcpp library. Returns {'value': result.text, 'corners':corners}, 
    where the corners are calculated clockwise: top L, top R, bottom R, bottom L. 
    """

    # no input guard/check
    if opencv_frame is None: return {}

    results = zxingcpp.read_barcodes(
        image=opencv_frame,                     # the input frame
        formats=zxingcpp.BarcodeFormat.QRCode,  # code format restricted to QR codes
        try_rotate=True,                        # decoder searches for barcodes in any direction
        try_downscale=True,                     # decoder also scans downscaled versions of the input; if False, it will only search in the resolution provided
        try_invert=True,                        # decoder also tries inverted (light on dark) barcodes
        try_denoise=True                        # decoder tries to scan code again after denoising. Default is false, likely results in speed loss
    )

    # returns an empty list if no detection
    if not results: return {}

    for result in results:
        pos = result.position

        corners = np.array([
            [pos.top_left.x, pos.top_left.y],               # top left corner position
            [pos.top_right.x, pos.top_right.y],             # top right corner position
            [pos.bottom_right.x, pos.bottom_right.y],       # bottom right corner position
            [pos.bottom_left.x, pos.bottom_left.y]          # bottom left corner position
        ], dtype=np.int32)

    return {'value': result.text, 'corners':corners}
