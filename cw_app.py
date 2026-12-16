from flask import Flask, Response, stream_with_context, request, render_template
from km7fox_cw.encoder.cw_keyer import CWKeyer
from km7fox_cw.encoder.cw_transmitter import CWTransmitter

app = Flask(__name__)
sk = None
cwt = None
decoder = None


@app.get("/")
def index():
	return render_template("index.html")

@app.route('/stream')
def stream():
    @stream_with_context
    def generate():
        for text in decoder:
            yield f"data: {text}\n\n"

    return Response(
        generate(),
        mimetype='text/event-stream',
        headers={
            'Cache-Control': 'no-cache',
            'X-Accel-Buffering': 'no'
        }
    )
    
@app.route('/set_mode/<string:mode>')
def set_mode(mode):
    global sk, cwt, decoder
    
    sk = CWKeyer()
    decoder = sk.run()
    cwt = CWTransmitter()
    
    sk.set_mode(mode)
    return {"status": "success", "message": f"Mode set to {mode}"}, 200

@app.route('/get_mode')
def get_mode():
    mode = sk.get_mode()
    return {"status": "success", "mode": mode}, 200

@app.route('/set_settings', methods=['POST'])
def set_settings():
    data = request.get_json()
    sk.set_settings(
        tone_on=data.get('tone_on', True),
        led_on=data.get('led_on', True),
        on_air=data.get('on_air', False)
    )
    cwt.set_settings(
        tone_on=data.get('tone_on', True),
        led_on=data.get('led_on', True),
        on_air=data.get('on_air', False)
    )
    return {"status": "success", "message": "Settings updated"}, 200

@app.route('/set_speed/<int:wpm>')
def set_speed(wpm):
    sk.set_speed(wpm)
    return {"status": "success", "message": f"Speed set to {wpm} WPM"}, 200

@app.route('/get_speed')
def get_speed():
    speed = sk.get_speed()
    return {"status": "success", "speed": speed}, 200

@app.route('/get_est_speed')
def get_est_speed():
    est_speed = sk.get_est_speed()
    return {"status": "success", "est_speed": est_speed}, 200
    
@app.route('/send', methods=['POST'])
def send():
    # Handle POST request for sending CW messages
    # get the message from the request and send it using CWTransmitter
    message = request.get_json().get('message')
    cwt.speed = sk.get_speed()  # Ensure the transmitter speed matches the keyer speed
    cwt.send(message)
    return {"status": "success", "message": f"Sent: {message}"}, 200

@app.route('/stop', methods=['POST'])
def stop():
    sk.stop()
    return {"status": "success", "message": "Keyer stopped"}, 200

if __name__ == "__main__":
	app.run(debug=True, use_reloader=False, threaded=True, host="0.0.0.0", port=5000)
 

