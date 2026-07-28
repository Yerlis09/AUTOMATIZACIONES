mkdir artifact 
rsync -av --exclude 'artifact' ./ artifact/

mkdir -p artifact/dist

rsync -av \
    --exclude='manifests/' \
    --exclude='.git/' \
    --exclude='artifact/' \
    . artifact/dist
