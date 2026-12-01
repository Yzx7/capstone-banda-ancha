#!/bin/bash
# ROL=video-srv: servidor iperf3 que recibe el "streaming" de vid-N.
iperf3 -s -D --logfile /var/log/iperf3.log
