#!/bin/bash
export DEBIAN_FRONTEND=noninteractive
sudo dpkg --add-architecture i386
sudo apt-get update -qq
sudo apt-get install -y -qq mariadb-server libboost-system1.83.0 libboost-filesystem1.83.0 libboost-thread1.83.0 libboost-regex1.83.0 libboost-program-options1.83.0 libboost-date-time1.83.0 liblog4cxx15 libmariadb3 libbotan-2-19 libcurl4t64 xvfb xdotool imagemagick unzip zip wine wine32:i386 libgl1-mesa-dri:i386 libgl1:i386 mesa-utils >/tmp/apt.log 2>&1; echo apt=$?
tail -3 /tmp/apt.log
cd /tmp && wget -q http://archive.ubuntu.com/ubuntu/pool/main/libj/libjsoncpp/libjsoncpp25_1.9.5-6build1_amd64.deb && sudo dpkg -i libjsoncpp25_1.9.5-6build1_amd64.deb >/dev/null; echo jsoncpp=$?
sudo fallocate -l 4G /swapfile 2>/dev/null; sudo chmod 600 /swapfile; sudo mkswap /swapfile >/dev/null; sudo swapon /swapfile; free -m | tail -1
printf '[mysqld]\nlower_case_table_names=1\nsql_mode=""\n' | sudo tee /etc/mysql/mariadb.conf.d/99-lc.cnf
echo APT_DONE
