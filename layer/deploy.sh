#!/bin/bash

# exit when any command fails
set -e

STAGE=${1:-"dev"}

cd ./layer/

rm -rf layer.zip
zip -r layer.zip python

aws lambda publish-layer-version \
    --region $AWS_REGION \
    --layer-name "hestia-$STAGE-python312-distribution" \
    --description "Distribution running on python 3.12" \
    --zip-file "fileb://layer.zip" \
    --compatible-runtimes python3.12
