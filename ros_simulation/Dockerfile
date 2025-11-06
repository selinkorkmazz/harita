# Resmi ROS Noetic tabanlı Ubuntu imajını kullan
FROM ros:noetic-ros-core

# Gerekli bağımlılıkları yükle
RUN apt-get update && apt-get install -y \
    python3-rosdep \
    python3-rosinstall \
    python3-rosinstall-generator \
    python3-wstool \
    build-essential \
    python3-catkin-tools \
    python3-pip \
    python3-setuptools \
    git \
    && rm -rf /var/lib/apt/lists/*

# BURAYA YENİ SATIRI EKLEYİN: python3'ü python olarak symlink yap
RUN ln -sf /usr/bin/python3 /usr/bin/python

# Catkin workspace'i oluştur
WORKDIR /catkin_ws/src
RUN /bin/bash -c "source /opt/ros/noetic/setup.bash && catkin_init_workspace"

# ROS paketinizi kopyala
COPY ./src /catkin_ws/src/

# Bağımlılıkları çöz ve paketi derle
WORKDIR /catkin_ws
RUN /bin/bash -c "source /opt/ros/noetic/setup.bash && rosdep init || true" 
RUN /bin/bash -c "source /opt/ros/noetic/setup.bash && rosdep update" 
RUN /bin/bash -c "source /opt/ros/noetic/setup.bash && rosdep install --from-paths src --ignore-src -r -y"
RUN /bin/bash -c "source /opt/ros/noetic/setup.bash && catkin_make"

# ROS ortamını ayarla (Docker Compose ile override edilecek ama iyi bir başlangıç)
ENV ROS_MASTER_URI=http://localhost:11311
ENV ROS_HOSTNAME=localhost

# Düğümü başlatmak için komut
CMD ["/bin/bash", "-c", "source /opt/ros/noetic/setup.bash && source /catkin_ws/devel/setup.bash && roslaunch position_publisher start_publisher.launch"]