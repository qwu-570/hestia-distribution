#!/bin/sh

# exit when any command fails
set -e

export PKG_DIR="python"

LIBRARY="distribution"
PKG_PATH="./layer/$PKG_DIR/lib/python3.12/site-packages/"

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

# remove utils package (in layer)
sed -i '/hestia-earth-utils.*/d' layer/requirements.txt || sed -i '' '/hestia-earth-utils.*/d' layer/requirements.txt

docker run --rm -v $(pwd):/var/task public.ecr.aws/sam/build-python3.12 pip install -r layer/requirements.txt -t $PKG_PATH

# copy the current library
rm -rf "${PKG_PATH}hestia_earth/${LIBRARY}/"
mkdir -p "${PKG_PATH}hestia_earth"
cp -R "./hestia_earth/${LIBRARY}/" "${PKG_PATH}hestia_earth/${LIBRARY}"

# remove numpy as already included in another layer
rm -rf ${PKG_PATH}numpy*

# Removing nonessential files
find ${PKG_PATH} -type d -name "tests" -exec rm -r {} +
rm -rf ${PKG_PATH}*.dist-info

# remove tests
rm -rf $PKG_PATH/tests
# remove numpy as already included in another layer
rm -rf $PKG_PATH/numpy*
