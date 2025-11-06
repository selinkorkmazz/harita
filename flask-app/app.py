import os
from flask import Flask, send_from_directory
from flask_socketio import SocketIO, emit
import threading
import time
import roslibpy

app = Flask(__name__, static_folder='static')
app.config['SECRET_KEY'] = 'super_secret_key' # Üretim için güçlü bir anahtar kullanın
socketio = SocketIO(app, cors_allowed_origins="*")

# ROS bağlantısı için global değişkenler
ros_client = None
ros_topic_subscriber = None
ros_connected = False

# ROSBridge bağlantısı için environment değişkenleri
# docker-compose.yml'den gelen rosbridge servisinin adı ve portu
ROSBRIDGE_HOST = os.environ.get('ROSBRIDGE_HOST', 'localhost')
ROSBRIDGE_PORT = int(os.environ.get('ROSBRIDGE_PORT', 9090)) # rosbridge'in varsayılan WebSocket portu

# ROS'a bağlanma ve topic dinleme fonksiyonu
def connect_to_ros():
    global ros_client, ros_topic_subscriber, ros_connected

    # Bağlantı denemelerini sürekli yap
    while not ros_connected:
        try:
            # Burası değişti: ROS Master yerine rosbridge_server'a bağlanıyoruz
            print(f"[ROS] Attempting to connect to ROSBridge at ws://{ROSBRIDGE_HOST}:{ROSBRIDGE_PORT}...")
            ros_client = roslibpy.Ros(host=ROSBRIDGE_HOST, port=ROSBRIDGE_PORT)
            
            # Bağlantıyı non-blocking ve ayrı bir thread'de çalıştırmak için
            # run_forever() yerine run() kullanıyoruz ve terminate() ile kontrol ediyoruz.
            ros_client.run_forever(timeout=1.0) # Bağlantı tamamlanana kadar blokla, sonra devam et

            if ros_client.is_connected:
                ros_connected = True
                print(f"[ROS] Connected to ROSBridge at {ROSBRIDGE_HOST}:{ROSBRIDGE_PORT}.")

                # Topic'i dinlemeye başla
                # ROS Master'dan doğrudan değil, rosbridge üzerinden gelecek topic
                ros_topic_subscriber = roslibpy.Topic(ros_client, '/robot_position', 'geometry_msgs/PoseStamped')
                ros_topic_subscriber.subscribe(lambda message: handle_ros_message(message))
                print(f"[ROS] Subscribed to topic /robot_position via ROSBridge.")
            else:
                print(f"[ROS] Failed to connect to ROSBridge. Retrying in 5 seconds...")
                time.sleep(5)

        except roslibpy.core.RosTimeoutError:
            print(f"[ROS] RosTimeoutError: ROSBridge not available at {ROSBRIDGE_HOST}:{ROSBRIDGE_PORT}. Retrying in 5 seconds...")
            time.sleep(5)
        except Exception as e:
            print(f"[ROS] An error occurred during ROS connection: {e}. Retrying in 5 seconds...")
            time.sleep(5)
        finally:
            if not ros_connected and ros_client and ros_client.is_connected: # Başarısız bağlantıda terminate et
                 ros_client.terminate()


# ROS'tan gelen mesajları işleyen ve SocketIO ile yayınlayan fonksiyon
def handle_ros_message(message):
    try:
        # ROS PoseStamped mesajından konumu al
        # Önceki yorumunuzdan anladığım kadarıyla y'yi enlem, x'i boylam olarak kullanıyorsunuz.
        latitude = message['pose']['position']['y']
        longitude = message['pose']['position']['x']

        # WebSocket üzerinden bağlı istemcilere yayınla
        socketio.emit('position_update', {'lat': latitude, 'lon': longitude})
        # print(f"[Flask-WS] Emitted position: Lat {latitude:.6f}, Lon {longitude:.6f}")
    except Exception as e:
        print(f"[Flask-WS] Error processing ROS message: {e}")

# Flask API endpoint'leri
@app.route('/api/status')
def get_status():
    return {"ros_connected": ros_connected, "message": "Flask is running."}

# React build dosyalarını sun
@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve(path):
    if path != "" and os.path.exists(app.static_folder + '/' + path):
        return send_from_directory(app.static_folder, path)
    else:
        return send_from_directory(app.static_folder, 'index.html')

# WebSocket olayları
@socketio.on('connect')
def test_connect():
    print('[Socket.IO] Client connected')
    emit('my response', {'data': 'Connected to Flask Socket.IO'})

@socketio.on('disconnect')
def test_disconnect():
    print('[Socket.IO] Client disconnected')
    if ros_client and ros_client.is_connected:
        ros_client.terminate() # Flask istemcisi ayrıldığında ROS bağlantısını da sonlandır

# Flask uygulamasını başlatmadan önce ROS bağlantısını başlat
if __name__ == '__main__':
    # ROS bağlantısını ayrı bir thread'de başlat
    ros_thread = threading.Thread(target=connect_to_ros, daemon=True)
    ros_thread.start()

    # Flask uygulamasını SocketIO ile başlat
    socketio.run(app, debug=True, host='0.0.0.0', port=5000, allow_unsafe_werkzeug=True)