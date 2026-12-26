set -eo pipefail; cd ~/goli/src; python3 build.py | tail -1; python3 rick.py; python3 scan.py; python3 pack.py; python3 finish.py; echo DONE
