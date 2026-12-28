#!/bin/bash
set -e
cat > /etc/systemd/system/minitel-kbd.service << 'UNIT'
[Unit]
Description=Pilote clavier Minitel 1B
After=multi-user.target

[Service]
Type=simple
ExecStart=/home/user/mkvenv/bin/python /home/user/keyboard.py
WorkingDirectory=/home/user
User=root
Restart=on-failure

[Install]
WantedBy=multi-user.target
UNIT
systemctl daemon-reload
systemctl enable minitel-kbd.service
systemctl start minitel-kbd.service
echo "========================================"
echo " Pilote clavier Minitel 1B installe."
echo " Service: minitel-kbd.service"
echo " Script:  /home/user/keyboard.py"
echo " Logs:    journalctl -u minitel-kbd.service"
echo "========================================"