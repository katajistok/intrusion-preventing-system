#!/bin/bash

DEVICE="/dev/video0"

echo "Waiting for camera device $DEVICE..."

for i in {1..20}; do
    if [ -e "$DEVICE" ]; then
        echo "Camera detected at $DEVICE"
        exec python3 app.py
    fi
    echo "Camera not ready yet... retrying ($i/20)"
    sleep 1
done

echo "ERROR: Camera device $DEVICE did not appear. Exiting."
exit 1