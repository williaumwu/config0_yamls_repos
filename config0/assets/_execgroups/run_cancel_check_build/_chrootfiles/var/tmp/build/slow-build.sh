#!/bin/sh
# User story 20, Cancel of a run: a build that is still running when Cancel is
# pressed and ends by itself. It creates nothing.
set -eu

echo "run_cancel_check_build: sleeping 480 seconds"
sleep 480
echo "run_cancel_check_build: the build ran to its end"
