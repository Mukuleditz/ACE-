#!/data/data/com.termux/files/usr/bin/bash
echo "[ACE] Booting..."
kill $(pgrep -f ace_server) 2>/dev/null
sleep 1
python /data/data/com.termux/files/home/ace/ace_server.py &
sleep 2
echo "[ACE] Online at http://localhost:5000"
python /data/data/com.termux/files/home/ace/ace_monitor.py &
echo "[ACE] Monitor Online"
python /data/data/com.termux/files/home/ace/ace_monitor.py &
echo "[ACE] Monitor Online"
