#!/bin/bash
# Envoie public/ sur l'hébergement Infomaniak par SSH (clé, jamais de mot de passe dans ce dépôt).
# Configuration dans deploy.conf (non versionné), voir deploy.conf.example.
set -euo pipefail
cd "$(dirname "$0")"
source ./deploy.conf
python -I build.py | tee /dev/stderr | grep -q "manquant : rien" || { echo "Refus : informations légales incomplètes dans build.py (LEGAL)."; exit 1; }
SSH="ssh -i $KEY -o IdentitiesOnly=yes"
$SSH "$HOST" "test -d '$REMOTE_DIR'" || { echo "Dossier distant introuvable : $REMOTE_DIR"; exit 1; }
# Garde-fou : ne jamais écraser un site existant qui n'est pas le nôtre.
if ! $SSH "$HOST" "test -f '$REMOTE_DIR/.ryuuku-site' || [ -z \"\$(ls -A '$REMOTE_DIR' 2>/dev/null | grep -v '^\.')\" ]"; then
  echo "Le dossier distant contient déjà un autre site : arrêt. Vérifier REMOTE_DIR."; exit 1
fi
tar -C public -cf - . | $SSH "$HOST" "tar -C '$REMOTE_DIR' -xf - && touch '$REMOTE_DIR/.ryuuku-site'"
echo "Publié dans $HOST:$REMOTE_DIR"
