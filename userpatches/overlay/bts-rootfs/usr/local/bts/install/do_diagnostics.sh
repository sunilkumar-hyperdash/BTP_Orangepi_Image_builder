#!/bin/bash
set -e

cd /usr/local/bts/install/
supervisorctl stop all
python3 Test_simplificado_BTS.py
echo "Press enter to finish"
read

