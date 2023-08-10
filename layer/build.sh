#!/bin/sh

# exit when any command fails
set -e

export PKG_DIR="python"

LIBRARY="distribution"
PKG_PATH="./layer/$PKG_DIR/lib/python3.9/site-packages/"

rm -rf "./layer/${PKG_DIR}" && mkdir -p "./layer/${PKG_DIR}"

PACKAGE_PATH="package.json"
PACKAGE_VERSION=$(cat $PACKAGE_PATH \
  | grep version \
  | head -1 \
  | awk -F: '{ print $2 }' \
  | sed 's/[",]//g' \
  | tr -d '[[:space:]]')

# create requirements.txt
cp requirements.txt layer/requirements.txt

# remove libraries included in other layers
sed -i -e 's/hestia_earth.utils>=0.10.0//g' layer/requirements.txt
sed -i -e 's/numpy>=1.22.0//g' layer/requirements.txt
sed -i -e 's/pandas>=1.2.0//g' layer/requirements.txt
sed -i -e 's/pymc==4.4.0//g' layer/requirements.txt

docker run --rm -v $(pwd):/var/task public.ecr.aws/sam/build-python3.9 pip install -r layer/requirements.txt -t $PKG_PATH

# copy the current library
mkdir -p ${PKG_PATH}hestia_earth
cp -R "./hestia_earth/${LIBRARY}/" "${PKG_PATH}hestia_earth/${LIBRARY}"

# Removing nonessential files
find ${PKG_PATH} -type d -name "tests" -exec rm -r {} +
rm -rf ${PKG_PATH}*.dist-info
