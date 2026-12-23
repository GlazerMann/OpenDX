#!/bin/sh
# SPDX-License-Identifier: MIT
# Run only the noninteractive demonstrations with a bounded runtime.
set -eu
cd "$(dirname "$0")"
for demo in 00-basic.py 04-value_hdlr.py 06-msg_hdlr.py 14-value_relay.py
do
    timeout 60 "${PYTHON:-python3}" "$demo"
done
