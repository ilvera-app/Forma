"""Pin two discriminative sensors. Only local classification, no external inference."""
from supply import *
NLI=CACHE/'entailment'
TINY=CACHE/'tiny'
if __name__=='__main__':
    assert __debug__
    for tag in sys.argv[1:]:
        common=['config.json','model.safetensors','tokenizer.json','README.md']
        if tag=='nli':
            hf('cross-encoder/nli-deberta-v3-xsmall','a150876415327c80daeff35ca6f68f5ed8cf5c24',NLI,common+['tokenizer_config.json','special_tokens_map.json','added_tokens.json'])
        elif tag=='tiny':
            hf('wkcn/TinyCLIP-ViT-39M-16-Text-19M-YFCC15M','07a4b0bc751cb64fecd2b661c048c1dd98d69444',TINY,common+['preprocessor_config.json'])
        else:raise ValueError(tag)
