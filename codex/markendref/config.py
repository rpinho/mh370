from pathlib import Path
from hashlib import sha256
root = Path('<local>')
for path, digest in {
 'src/engines.py':'ea05e7b2462c6c190a68c3990918450327d19c9edf660d64c600ac7b8c6c9960',
 'src/search_runner.py':'f81861ea48da4aea6e227a91ab872cbce0163fbb089f65ae8d58b0412aa0eaf1',
 'src/physics.py':'5bdac72b4464f9154b5b25aa1747281c80407b8a4658c8c2b08c970178348f8e',
 'results/viable_endpoints.npz':'db9bd447f79f4286583660dc70bd22e548f576d69be93ea64f7c56b2366aed83',
 'data/raw/ncep_r2_20140307_08.npz':'bc944d63c8fe73de877c1d608a80f0dd721e2c49359916d3777ca1bf3e9a4c6a',
}.items():
    assert sha256((root/path).read_bytes()).hexdigest()==digest
classes=['class2a_full_glide','class2b_rec_glide']
