FROM ros:noetic-ros-core

# rosbridge_server ve bağımlılıklarını yükle
RUN apt-get update && apt-get install -y \
    ros-noetic-rosbridge-server \
    && rm -rf /var/lib/apt/lists/*

# ROS ortamını ayarla (Docker Compose ile override edilecek)
ENV ROS_MASTER_URI=http://localhost:11311

# rosbridge_websocket.launch dosyasını başlatma komutu
CMD ["roslaunch", "rosbridge_server", "rosbridge_websocket.launch"]