[Unit]
Description=Auto-start recording script

[Service]
ExecStart=/usr/bin/python3 /home/camera11/lowFrameTest.py
WorkingDirectory=/home/camera11
StandardOutput=append:/home/camera11/autorecord.log
StandardError=append:/home/camera11/autorecord_error.log

[Install]
WantedBy=multi-user.target

