/*
 * In-browser QR scanner.
 * Opens the device camera with getUserMedia, decodes frames with zxing-wasm
 * (zxing-cpp compiled to WebAssembly, the same engine the old Python code used),
 * outlines the code, and shows its value in a dialog.
 */
(() => {
    const SCAN_INTERVAL_MS = 120;           // pause between decode attempts
    const CAMERA_STORAGE_KEY = 'qrScanner.cameraId';
    const OUTLINE_COLOR = 'rgb(42, 154, 207)';
    const REPEAT_CLEAR_MS = 1500;           // a dismissed code must be out of view this long to pop up again

    const READER_OPTIONS = {
        formats: ['QRCode'],
        tryHarder: true,
        tryRotate: true,        // codes at any angle
        tryInvert: true,        // light-on-dark codes
        tryDownscale: true,     // also scan smaller versions of large frames
        maxNumberOfSymbols: 1,
    };

    const video = document.getElementById('camera-video');
    const overlay = document.getElementById('camera-overlay');
    const overlayCtx = overlay.getContext('2d');
    const statusEl = document.getElementById('camera-status');
    const cameraSelect = document.getElementById('camera-select');
    const dialog = document.getElementById('scan-dialog');
    const scanValue = document.getElementById('scan-value');

    // Off-screen canvas used to grab pixels from the video for the decoder.
    const grabCanvas = document.createElement('canvas');
    const grabCtx = grabCanvas.getContext('2d', { willReadFrequently: true });

    let stream = null;
    let scanGeneration = 0;     // bumps on every camera (re)start so stale loops exit
    let paused = false;
    let dismissedValue = null;  // last value the user closed; ignored while it stays in view
    let dismissedLastSeen = 0;

    function setStatus(message) {
        statusEl.textContent = message || '';
        statusEl.hidden = !message;
    }

    // ---- decoder -------------------------------------------------------------

    const { prepareZXingModule, readBarcodes } = window.ZXingWASM;
    prepareZXingModule({
        overrides: {
            // Serve the .wasm from this app instead of the default CDN, so it works offline.
            locateFile: (path, prefix) => path.endsWith('.wasm') ? window.ZXING_WASM_URL : prefix + path,
        },
    });

    // ---- camera --------------------------------------------------------------

    function stopStream() {
        if (stream) {
            stream.getTracks().forEach(t => t.stop());
            stream = null;
        }
        video.srcObject = null;
    }

    async function openCamera(deviceId) {
        const base = { width: { ideal: 1280 }, height: { ideal: 720 } };
        if (deviceId) {
            try {
                return await navigator.mediaDevices.getUserMedia({
                    video: { ...base, deviceId: { exact: deviceId } }, audio: false,
                });
            } catch (err) {
                // Saved camera is gone or unavailable: fall back to the default below.
                if (err.name === 'NotAllowedError') throw err;
            }
        }
        // Prefer the rear camera on phones and tablets.
        return navigator.mediaDevices.getUserMedia({
            video: { ...base, facingMode: { ideal: 'environment' } }, audio: false,
        });
    }

    async function populateCameraList(activeId) {
        const devices = await navigator.mediaDevices.enumerateDevices();
        const cams = devices.filter(d => d.kind === 'videoinput');

        cameraSelect.replaceChildren(...cams.map((cam, i) => {
            const opt = document.createElement('option');
            opt.value = cam.deviceId;
            opt.textContent = cam.label || `Camera ${i + 1}`;
            opt.selected = cam.deviceId === activeId;
            return opt;
        }));
        cameraSelect.disabled = cams.length < 2;
    }

    async function startCamera(deviceId) {
        const generation = ++scanGeneration;
        stopStream();
        clearOverlay();
        setStatus('Starting camera…');

        try {
            stream = await openCamera(deviceId);
        } catch (err) {
            setStatus(describeCameraError(err));
            return;
        }
        if (generation !== scanGeneration) {   // another start happened meanwhile
            stream.getTracks().forEach(t => t.stop());
            return;
        }

        video.srcObject = stream;
        await video.play().catch(() => {});

        const activeId = stream.getVideoTracks()[0]?.getSettings().deviceId || '';
        if (activeId) localStorage.setItem(CAMERA_STORAGE_KEY, activeId);
        await populateCameraList(activeId);

        setStatus('');
        scanLoop(generation);
    }

    function describeCameraError(err) {
        switch (err && err.name) {
            case 'NotAllowedError':
                return 'Camera permission was denied. Allow camera access for this site and reload.';
            case 'NotFoundError':
            case 'OverconstrainedError':
                return 'No camera was found on this device.';
            case 'NotReadableError':
                return 'The camera is in use by another app or tab.';
            default:
                return `Could not start the camera: ${err && err.message ? err.message : err}`;
        }
    }

    // ---- scanning ------------------------------------------------------------

    async function scanLoop(generation) {
        while (generation === scanGeneration) {
            if (!paused && video.readyState >= video.HAVE_ENOUGH_DATA && video.videoWidth) {
                try {
                    const result = await scanFrame();
                    if (generation === scanGeneration && !paused && !isStillDismissed(result)) {
                        onDetected(result);
                    }
                } catch (err) {
                    console.error('QR decode failed', err);
                    if (err && /wasm|WebAssembly|fetch/i.test(String(err.message || err))) {
                        setStatus('Could not load the QR decoder. Check the console for details.');
                        return;
                    }
                }
            }
            await new Promise(r => setTimeout(r, SCAN_INTERVAL_MS));
        }
    }

    async function scanFrame() {
        const w = video.videoWidth;
        const h = video.videoHeight;
        if (grabCanvas.width !== w || grabCanvas.height !== h) {
            grabCanvas.width = w;
            grabCanvas.height = h;
        }
        grabCtx.drawImage(video, 0, 0, w, h);
        const results = await readBarcodes(grabCtx.getImageData(0, 0, w, h), READER_OPTIONS);
        return results.find(r => r.isValid && r.text) || null;
    }

    // True when there's nothing new to show: no code, or the one just dismissed is still in view.
    function isStillDismissed(result) {
        const now = performance.now();
        if (dismissedValue !== null && now - dismissedLastSeen > REPEAT_CLEAR_MS) {
            dismissedValue = null;
        }
        if (!result) return true;
        if (result.text === dismissedValue) {
            dismissedLastSeen = now;
            return true;
        }
        return false;
    }

    function clearOverlay() {
        overlayCtx.clearRect(0, 0, overlay.width, overlay.height);
    }

    function drawOutline(position) {
        // The overlay uses the video's pixel size and the same object-fit, so coordinates match.
        overlay.width = video.videoWidth;
        overlay.height = video.videoHeight;
        const { topLeft, topRight, bottomRight, bottomLeft } = position;

        overlayCtx.lineWidth = Math.max(3, overlay.width / 200);
        overlayCtx.strokeStyle = OUTLINE_COLOR;
        overlayCtx.beginPath();
        overlayCtx.moveTo(topLeft.x, topLeft.y);
        overlayCtx.lineTo(topRight.x, topRight.y);
        overlayCtx.lineTo(bottomRight.x, bottomRight.y);
        overlayCtx.lineTo(bottomLeft.x, bottomLeft.y);
        overlayCtx.closePath();
        overlayCtx.stroke();
    }

    function onDetected(result) {
        paused = true;
        drawOutline(result.position);
        scanValue.textContent = result.text;     // textContent: never interpret the code as HTML
        dialog.showModal();
    }

    // Closing the dialog (button or Esc) resumes scanning.
    dialog.addEventListener('close', () => {
        dismissedValue = scanValue.textContent;
        dismissedLastSeen = performance.now();
        clearOverlay();
        paused = false;
    });

    // ---- wiring --------------------------------------------------------------

    cameraSelect.addEventListener('change', () => startCamera(cameraSelect.value));

    // Release the camera when the page is left; restart it if the page comes back from cache.
    window.addEventListener('pagehide', () => { scanGeneration++; stopStream(); });
    window.addEventListener('pageshow', e => { if (e.persisted) startCamera(localStorage.getItem(CAMERA_STORAGE_KEY)); });

    if (!window.isSecureContext || !navigator.mediaDevices?.getUserMedia) {
        setStatus('Camera access needs HTTPS (or localhost). Open this page over https://.');
        return;
    }

    startCamera(localStorage.getItem(CAMERA_STORAGE_KEY));
})();
