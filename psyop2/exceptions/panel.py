"""© European Union, CC BY 4.0, normalized whitespace. See README."""
from .source import fetch
from functools import lru_cache
from hashlib import sha256

PANEL = {
'reply': {
'en': ('privacy', 28678, 184, 'b1a56e6e5efa1386b11cc86b6a2e540fabb8729b37c9d9de0f457fa48b8ae081'),
'fr': ('privacy', 33518, 228, '9127898f91eb22cd4c8d55ee15dee1fcf1100705cc82cb9d97fd1f9c08209d45'),
},
'research': {
'en': ('privacy', 48461, 399, '581dc7d52d07c24329727d5f4eadc850a0a52cdf547401eaef1e701e1979a3f0'),
'fr': ('privacy', 56794, 432, 'ef5ba73181f784d2f903c136d0af26a6deece5059131dabaaf1829b4fe9e4419'),
},
'instructions': {
'en': ('privacy', 68193, 307, 'b4eb199a1981e55f124df9ce2620678f7d2bdec0c7fef3550f101091ed55b2be'),
'fr': ('privacy', 79774, 401, '2085b65676c9cec2a91da49cfddd05c818eb328e7a589965b22ca2abf00a4497'),
},
'breach': {
'en': ('privacy', 68583, 370, 'd3327ce470720a494bfb05a72841a073e0c7bac1673f11545833dcce72ef0a65'),
'fr': ('privacy', 80277, 419, '9d66ee09b67c5c900a67e835572bed15e717cf83ba671cd90404303f5e33c5f9'),
},
'vote': {
'en': ('privacy', 164467, 117, '74c1a2abcfcbb802a203b3b0ba4120c80f677cd21e54b7440ebf60694193a038'),
'fr': ('privacy', 187463, 115, '265e295a63b2919f50250ee9ab8e62a5fb4d1174d625fc60a54ff1e1fea50c53'),
},
'contract': {
'en': ('consumer', 21094, 194, '225742e292f0f70c643e686cc12d2b92977f41231b9fc27df15a9ce3a24fe730'),
'fr': ('consumer', 23617, 219, 'bbc85a16b350e58a7543ab72fd5ae8632fefea3de864aca0467dab87d6dbfeb2'),
},
'refund': {
'en': ('consumer', 36951, 305, '24e8dcc92404b736ac27b917db8c96f76c6b3add9aeaf89c33091081849028e4'),
'fr': ('consumer', 41086, 323, '8b95e5fecc31038dfb4acadca94ed0d9320ab32c6d0a1d872ac8cf9a352a64b6'),
},
'pickup': {
'en': ('consumer', 39524, 382, 'b4773231398092d40551d86194f74bcaedab273acb0d9aa4dc8998c5a974b96b'),
'fr': ('consumer', 43943, 385, 'c399f73f35ebb81dcda229fe24c9aa90d8a21f24760ce7142bfcc17c65bfe644'),
},
'cost': {
'en': ('consumer', 40012, 189, '8331e1c67443413f8e6fbf44926f57df565757fe16e236e44bd4ae2af2adce17'),
'fr': ('consumer', 44435, 224, '070e8323b8dc387aa37f258325feb2d0682eaeeabb0c4e99fdc499a658275b63'),
},
'delivery': {
'en': ('consumer', 48069, 265, 'c3f395f2705949c985a4d0c0db02b89f4f71a834264cffaa9d35d4b8fd7b0aae'),
'fr': ('consumer', 53188, 272, 'f0ab71ba6fe437aadceb7f6a380cdc0d8e54c35ca9a5164717ea9bfba5bafb71'),
},
}
document = lru_cache(None)(fetch)
def passage(i,lang):
    key,start,size,digest=PANEL[i][lang]
    text=document(key,lang)[2][start:start+size]
    if sha256(text.encode()).hexdigest()!=digest:
        raise ValueError('Source drift '+i+lang)
    return text
