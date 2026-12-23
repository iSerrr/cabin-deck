"""Spike: see what the turn-signal stalk's Arduino prints on its serial port.

Run on the PC with the Arduino plugged in (close the Arduino Serial Monitor and the server first):
    pip install pyserial
    python spike_stalk.py            # finds the Leonardo / Pro Micro by its USB ids
    python spike_stalk.py COM5       # or name the port

Lists the serial ports, then prints the raw lines of the stalk with timestamps for 30 s.
"""

import argparse
import sys
import time

USB_VID, USB_PID = 0x2341, 0x8036
BAUD = 115200   # never 1200: that resets a Leonardo into its bootloader
LISTEN_SECONDS = 30.0


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Print the stalk Arduino's serial output.")
    parser.add_argument("port", nargs="?", help="serial port (default: find the Arduino)")
    return parser.parse_args()


def pick_port(ports: list) -> str | None:
    for port in ports:
        ids = f"{port.vid:04X}:{port.pid:04X}" if port.vid is not None else "no USB id"
        print(f"  {port.device}  {ids}  {port.description}")
    return next((p.device for p in ports if (p.vid, p.pid) == (USB_VID, USB_PID)), None)


def listen(link, seconds: float) -> None:
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        data = link.readline(256)
        if data:
            stamp = time.strftime("%H:%M:%S") + f".{int(time.time() * 1000) % 1000:03d}"
            print(f"{stamp}  {data.decode(errors='replace').rstrip()}", flush=True)


def main() -> None:
    args = parse_args()
    try:
        import serial
        from serial.tools import list_ports
    except ImportError:
        sys.exit("pyserial is not installed. Run: pip install pyserial")

    print("Serial ports:")
    found = pick_port(list_ports.comports())
    port = args.port or found
    if port is None:
        sys.exit(f"No Arduino {USB_VID:04X}:{USB_PID:04X} found. Check the USB cable or pass the port name.")

    try:
        with serial.Serial(port, BAUD, timeout=1) as link:
            print(f"Listening on {port} for {LISTEN_SECONDS:.0f} s. Move the lever. Ctrl+C to stop.")
            listen(link, LISTEN_SECONDS)
    except serial.SerialException as error:
        sys.exit(f"Cannot use {port}: {error}. Close the Arduino Serial Monitor and Cab Deck, then retry.")
    except KeyboardInterrupt:
        print("Stopped.")


if __name__ == "__main__":
    main()
