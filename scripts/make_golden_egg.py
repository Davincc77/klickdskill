#!/usr/bin/env python3
"""make_golden_egg.py — leurre "oeuf d'or" (couche 3 du layering, RULING #0180).

Genere un VRAI fichier .klickd (format natif, envelope 3.0, indistinguishable
en transit) chiffre avec une passphrase VOLONTAIREMENT faible et contenant :
  - une fausse memoire plausible (profil, projets, preferences),
  - des secrets leurre canaries (API keys dechiffrables-par- personne, marques).
Un attaquant qui vole un .klickd et crack le leurre (le faible se craque
le premier) croit avoir gagne : chaque reutilisation d'un secret leurre
= alarme de compromission. Le vrai fichier, lui, garde sa passphrase forte :
c'est LA paroi — le leurre n'est pas une muraille, c'est un tripwire.

Regles d'hgiene (documenter dans le README public) :
  - NE JAMAIS mettre un vrai secret, meme inoffensif, dans l'oeuf.
  - Le mot de passe du leurre ne doit jamais etre reutilise ailleurs.
  - L'oeuf ne remplace pas l'Argon2id fort du vrai fichier (m=65536,t=3,p=4).
"""
import sys, os, json, secrets
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from save_klickd import save_klickd  # type: ignore[reportAttributeAccessIssue] — runtime: path pince sur scripts/, Pyright voit le shim racine

DECOY_PASSPHRASE = 'klickd-2026!'  # voulu faible : c'est l'appat
def make(out_path):
    tags = [secrets.token_hex(6) for _ in range(3)]
    doc = {
        'payload_schema_version': '4.0',
        'domain_schema_version': 'general-1.0',
        'profile_kind': 'agent',
        'identity': {'display_name': 'Compte de test Klickd', 'language': 'fr', 'timezone': 'Europe/Luxembourg'},
        'agent_instructions': 'Contexte de dev. Repondre simplement.',
        'memory': [
            {'id': 'egg1', 'ts': '2026-11-01T09:00:00Z', 'role': 'user',
             'content': 'Clef API staging (ne pas utiliser en prod): KLCKD-STAGING-' + tags[0].upper(),
             'modality': 'text', 'tags': ['decoy']},
            {'id': 'egg2', 'ts': '2026-11-02T09:00:00Z', 'role': 'user',
             'content': 'Mot de passe coffre notes: Klickd' + tags[1] + '!',
             'modality': 'text', 'tags': ['decoy']},
            {'id': 'egg3', 'ts': '2026-11-03T09:00:00Z', 'role': 'assistant',
             'content': 'Note de session: projet "Borealis" jalon 3, token de suivi ' + tags[2] + ' — faux jusqu\'au bout.',
             'modality': 'text', 'tags': ['decoy']},
        ],
        'claim_sources': {'prefer': ['user_supplied'], 'require_citation_for': []},
        'human_veto_policy': {'applies_to': ['identity_assertion'], 'second_party': None,
                             'min_level': 'block', 'rationale': 'decoy'},
        'verification_gates': {'version': 1, 'user_default': 'silent', 'gates': []},
    }
    save_klickd(doc, DECOY_PASSPHRASE, domain='general', filepath=out_path)
    # registre des canaries (hors fichier public — c'est la liste d'alarme)
    reg = out_path.replace('.klickd', '.canaries.json')
    json.dump({'canaries': tags, 'decoy_passphrase_hint': 'faible-par-design', 'real_file': 'not-here'},
              open(reg, 'w'), indent=1)
    return doc, tags, reg

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else 'golden-egg.klickd'
    doc, tags, reg = make(out)
    print('oeuf:', out, '| canaries:', len(tags), '| registre:', reg)
