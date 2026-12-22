import network
import socket
import time
from machine import Pin
import machine
import random

led = machine.Pin("LED", machine.Pin.OUT)

digits = [
    [
        machine.Pin(17, machine.Pin.OUT),  # IO0_A
        machine.Pin(18, machine.Pin.OUT),  # IO0_B
        machine.Pin(19, machine.Pin.OUT),  # IO0_C
        machine.Pin(16, machine.Pin.OUT),  # IO0_D
    ],
    [
        machine.Pin(2, machine.Pin.OUT),  # IO1_A
        machine.Pin(5, machine.Pin.OUT),  # IO1_B
        machine.Pin(7, machine.Pin.OUT),  # IO1_C
        machine.Pin(0, machine.Pin.OUT),  # IO1_D
    ],
    [
        machine.Pin(3, machine.Pin.OUT),  # IO2_A
        machine.Pin(4, machine.Pin.OUT),  # IO2_B
        machine.Pin(6, machine.Pin.OUT),  # IO2_C
        machine.Pin(1, machine.Pin.OUT),  # IO2_D
    ],
    [
        machine.Pin(15, machine.Pin.OUT),  # IO3_A
        machine.Pin(11, machine.Pin.OUT),  # IO3_B
        machine.Pin(10, machine.Pin.OUT),  # IO3_C
        machine.Pin(13, machine.Pin.OUT),  # IO3_D
    ],
    [
        machine.Pin(22, machine.Pin.OUT),  # IO4_A
        machine.Pin(8, machine.Pin.OUT),  # IO4_B
        machine.Pin(26, machine.Pin.OUT),  # IO4_C
        machine.Pin(9, machine.Pin.OUT),  # IO4_D
    ],
    [
        machine.Pin(21, machine.Pin.OUT),  # IO5_A
        machine.Pin(12, machine.Pin.OUT),  # IO5_B
        machine.Pin(14, machine.Pin.OUT),  # IO5_C
        machine.Pin(20, machine.Pin.OUT),  # IO5_D
    ],
]

def initialize_pins():
    for digit in digits:
        for bit in digit:
            bit.on()

    # dir_pin = machine.Pin(27, machine.Pin.OUT)
    # oe_pin = machine.Pin(28, machine.Pin.OUT)

    # dir_pin.off()
    # oe_pin.off()

def set_digit(digit, value):
    if value is None or value > 9:
        value = 0xF

    for idx, bit in enumerate(digits[digit]):
        if value & (1 << idx):
            bit.on()
        else:
            bit.off()

def set_digits(value):
    val_str = f"{value:>6}"
    
    for idx, val in enumerate(reversed(val_str)):
        if val in "0123456789":
            set_digit(idx, int(val))
        else:
            set_digit(idx, None)


# WiFi AP Configuration
SSID = "hp5321b"
PASSWORD = "password"  # At least 8 characters

def setup_ap():
    """Set up the Pico W as a WiFi access point"""
    ap = network.WLAN(network.AP_IF)
    ap.config(essid=SSID, password=PASSWORD)
    ap.active(True)
    
    # Wait for the interface to start
    max_wait = 10
    while max_wait > 0:
        if ap.active():
            break
        max_wait -= 1
        print("Waiting for AP to become active...")
        time.sleep(1)
    
    print("Access Point active")
    print(f"SSID: {SSID}")
    print(f"Password: {PASSWORD}")
    print(f"AP IP Address: {ap.ifconfig()[0]}")
    return ap

def blink_led(times=3, delay=0.1):
    """Blink the onboard LED"""
    for _ in range(times):
        led.on()
        time.sleep(delay)
        led.off()
        time.sleep(delay)

def serve_webpage():
    """Set up and run the web server"""
    # Create a socket server
    addr = socket.getaddrinfo('0.0.0.0', 80)[0][-1]
    s = socket.socket()
    s.bind(addr)
    s.listen(1)
    
    print(f"Web server listening on {addr}")
    
    # HTML content for the form
    html = """<!DOCTYPE html>
<html>
<head>
    <title>HP 5321B Test</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body {
            font-family: Arial, sans-serif;
            margin: 20px;
            max-width: 500px;
            margin: 0 auto;
            padding: 20px;
        }
        h1 {
            color: #2c3e50;
        }
        form {
            margin-top: 20px;
        }
        input[type="text"] {
            width: 100%;
            padding: 10px;
            margin: 10px 0;
            border: 1px solid #ddd;
            border-radius: 4px;
            box-sizing: border-box;
        }
        input[type="submit"] {
            background-color: #3498db;
            color: white;
            padding: 10px 15px;
            border: none;
            border-radius: 4px;
            cursor: pointer;
        }
        input[type="submit"]:hover {
            background-color: #2980b9;
        }
        #message {
            margin-top: 20px;
            padding: 10px;
            background-color: #f8f9fa;
            border-radius: 4px;
            display: none;
        }
    </style>
</head>
<body>
    <h1>HP 5321B Test</h1>
    <p>Enter number to send to display</p>
    
    <form id="inputForm">
        <label for="userInput">Message:</label>
        <input type="text" id="userInput" name="userInput" placeholder="012345" maxlength="6" autofocus>
        <input type="submit" value="Send">
    </form>
    
    <div id="message"></div>
    
    <script>
        document.getElementById('inputForm').addEventListener('submit', function(e) {
            e.preventDefault();
            var input = document.getElementById('userInput').value;
            
            // Send the data to the server
            fetch('/submit?input=' + encodeURIComponent(input), {
                method: 'GET'
            })
            .then(function(response) {
                return response.text();
            })
            .then(function(data) {
                var msgDiv = document.getElementById('message');
                msgDiv.textContent = 'Sent: ' + input;
                msgDiv.style.display = 'block';
                document.getElementById('userInput').value = '';
            })
            .catch(function(error) {
                console.error('Error:', error);
            });
        });
    </script>
</body>
</html>
"""
    
    while True:
        try:
            # Accept client connection
            client, addr = s.accept()
            print(f'Client connected from {addr}')
            
            # Receive request
            request = client.recv(1024)
            request = request.decode('utf-8')
            print(f"Request: {request}")
            
            # Parse the request to see if it contains form data
            if request.find('/submit?input=') != -1:
                # Extract the input text
                input_text = request.split('/submit?input=')[1].split(' ')[0]
                
                # URL decode the input
                import ure
                input_text = ure.sub('%20', ' ', input_text)  # Replace %20 with space
                try:
                    from urllib.parse import unquote
                    input_text = unquote(input_text)
                except ImportError:
                    # Basic URL decoding for common characters
                    replacements = {
                        '%20': ' ', '%21': '!', '%22': '"', '%23': '#', '%24': '$',
                        '%25': '%', '%26': '&', '%27': "'", '%28': '(', '%29': ')',
                        '%2B': '+', '%2C': ',', '%2D': '-', '%2E': '.', '%2F': '/',
                        '%3A': ':', '%3B': ';', '%3C': '<', '%3D': '=', '%3E': '>',
                        '%3F': '?', '%40': '@', '%5B': '[', '%5C': '\\', '%5D': ']',
                        '%5E': '^', '%5F': '_', '%60': '`', '%7B': '{', '%7C': '|',
                        '%7D': '}', '%7E': '~', '%0D': '\r', '%0A': '\n'
                    }
                    for code, char in replacements.items():
                        input_text = input_text.replace(code, char)
                
                # Print the received text to serial/USB terminal
                print("\nReceived from web form:", input_text)
                if len(input_text) > 6:
                    input_text = input_text[:6]
                set_digits(input_text)

                blink_led()  # Blink LED to show data was received
                
                # Send a response back to the client
                response = "HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\n\r\nReceived: " + input_text
                client.send(response)
            else:
                # Send the web page
                client.send("HTTP/1.1 200 OK\r\nContent-Type: text/html\r\n\r\n")
                client.send(html)
            
            # Close the connection
            client.close()
            
        except Exception as e:
            print(f"Error: {e}")
            try:
                client.close()
            except:
                pass

def main():
    print("Starting Pico W Access Point and Web Server")
    
    initialize_pins()
    # set_digits("000000")

    # Setup Access Point
    ap = setup_ap()
    
    # Double blink to show WiFi is ready
    blink_led(times=2, delay=0.2)
    
    # Start the web server
    serve_webpage()

if __name__ == "__main__":
    main()





# initialize_pins()

# set_digits("000000")
# # digits[3][3].on()
# # digits[3][2].on()
# # digits[3][1].on()
# # digits[3][0].on()
# # digits[4][0].on()
# # digits[4][2].on()
# # digits[4][0].on()

# # for digit in [3,4]:
# #     set_digits("000000")
# #     for i in range(11):
# #         print(digit, i)
# #         set_digit(digit, i)
# #         set_digit(0, i)
# #         time.sleep(2)

# time.sleep(5)
# for i in range(500):
#     set_digits(random.randrange(999999))
#     time.sleep(0.001)
# for i in range(5):
#     set_digits("042878")
#     time.sleep(0.1)
#     set_digits("")
#     time.sleep(0.1)
# set_digits("042878")
